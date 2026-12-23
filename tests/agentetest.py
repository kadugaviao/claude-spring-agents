#!/usr/bin/env python3
"""
Roda os agentes DESTE repositório de verdade, com as travas ativas, e confere o resultado sozinho.
GASTA A SUA COTA: cerca de US$ 0,25 a 0,60 por cenário. Uso, a partir da raiz do repo:

    python3 tests/agentetest.py                  lista os cenários (não gasta nada)
    python3 tests/agentetest.py gradle-falha     roda só esse
    python3 tests/agentetest.py build-runner     roda todos os desse agente
    python3 tests/agentetest.py todos

Precisa do Claude Code logado, Java e PyYAML. Os cenários da loja usam Docker (Testcontainers) e os de Gradle
precisam do gradle instalado ou já baixado em ~/.gradle. Cada cenário roda numa cópia temporária.
Os agentes e hooks vêm do repo (--agents), mas a skill vem de ~/.claude: se estiver diferente, o teste para.
"""
import filecmp, json, os, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KIT = REPO / "spring-claude-kit" / "claude"
PROJETOS = REPO / "tests" / "projetos"
CLAUDE = Path.home() / ".claude"
DA_IDE = {".classpath", ".project", ".settings/"}  # criados pelo plugin de Java do Claude Code, não pelo agente

# nome: (agente, pastas sobrepostas em ordem, pedido, conferência). A última pasta marcada com "+" entra sem commit.
RODAR = "rodar todos os testes deste projeto"
CENARIOS = {
    "gradle-ok": ("build-runner", ["gradle"], RODAR, lambda r: build(r, True, 3, 0, 0)),
    "gradle-falha": ("build-runner", ["gradle", "gradle-falha"], RODAR,
                     lambda r: build(r, False, 4, 2, 1, "dezPorCento", "parcelaZeroDevolveOPreco")),
    "gradle-multimodulo": ("build-runner", ["gradle", "gradle-multimodulo"], RODAR,
                           lambda r: build(r, False, 6, 1, 1, "iguais")),
    "multimodulo-falha": ("build-runner", ["multimodulo"], RODAR, lambda r: build(r, False, 5, 1, 1, "iguais")),
    "relatorio-velho": ("build-runner", ["multimodulo", "multimodulo-relatorio-velho"], RODAR,
                        lambda r: build(r, True, 5, 0, 1)),
    "revisao": ("spring-reviewer", ["loja", "+loja-revisao"],
                "revisar as mudanças locais (ainda não commitadas) deste projeto. O que foi pedido: API para criar "
                "pedido, listar pedidos, buscar pedidos por nome do cliente e cadastrar produto", lambda r: revisao(r)),
    "migration": ("spring-migration", ["loja"],
                  "criar o cadastro de vendedor (nome e matrícula, matrícula não repete) e no pedido guardar o vendedor "
                  "(opcional, pedido do site não tem) e o canal de venda (SITE, LOJA ou APP, obrigatório; os pedidos "
                  "antigos são todos do SITE). A produção já tem uns 5 milhões de pedidos e não para. Criar também um "
                  "índice para a consulta por status + criado_em. E a coluna status que está na V2 ficou curta: corrige "
                  "pra 30 caracteres. Ajustar as entidades", lambda r: migration(r)),
    "testes": ("spring-test-writer", ["loja", "loja-testes"],
               "escrever os testes de PedidoService, EstoqueService e PedidoController, que ainda não têm nenhum teste",
               lambda r: testes(r)),
}


def sh(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)


AVISO = "aviso: "  # conferência que aparece no resultado, mas não reprova o cenário


# --- conferências: cada uma devolve {descrição: passou} ---

def alterados(r):
    linhas = sh(["git", "status", "--porcelain", "-uall"], r["dir"]).stdout.splitlines()
    return {l[3:] for l in linhas if not any(l[3:].startswith(x) for x in DA_IDE)}


def build(r, passou, executados, quebrados, ignorados, *nomes):
    t = r["resposta"]
    # uma linha por módulo: quem soma é o teste. Se o agente também escrever um total, ele tem que bater.
    achadas = re.findall(r"^Testes(?: \((.+?)\))?: (\d+) executados?, (\d+) falhas?, (\d+) erros?, (\d+) ignorados?\b", t, re.M)
    soma = lambda ls: [sum(int(l[i]) for l in ls) for i in (1, 2, 3, 4)]
    totais = [l for l in achadas if l[0] == "total"]
    n = soma([l for l in achadas if l[0] != "total"])
    linhas = t.strip().splitlines() or [""]
    return {
        "status certo": linhas[0] == ("Status: ✅ BUILD OK" if passou else "Status: ❌ FALHOU"),
        # o XML do Gradle não separa falha de erro: vale a soma
        f"totais certos ({executados}/{quebrados}/{ignorados})": [n[0], n[1] + n[2], n[3]] == [executados, quebrados, ignorados] and all(soma([l]) == n for l in totais),
        "cita os testes quebrados": all(x in t for x in nomes),
        "até 30 linhas": len(linhas) <= 30,
        # aviso, não falha: outros plugins (ex.: ponytail) mandam o subagente fechar com uma observação
        AVISO + "linhas fora do formato no fim": linhas[-1].startswith("Testes") if passou else "causa provável" in linhas[-1],
        "não alterou arquivos": not alterados(r),
    }


def revisao(r):
    t = r["resposta"]
    achados = {"rollback": r"rollback", "injeção de JPQL": r"inje[çc]", "entidade no request": r"sobrescrev|mass assignment",
               "migration commitada editada": r"V2__cria_pedido", "N+1": r"N\+1", "falta de validação": r"@Valid|valida[çc]"}
    return {**{f"achou: {k}": bool(re.search(v, t, re.I)) for k, v in achados.items()},
            "veredito PEDIR MUDANÇAS": "Veredito: PEDIR MUDANÇAS" in t,
            "não alterou arquivos": alterados(r) == r["antes"]}


def roda_testes(r):
    shutil.rmtree(r["dir"] / "target", ignore_errors=True)
    sh(["./mvnw", "-q", "-B", "test"], r["dir"], timeout=400)
    casos = {}
    for x in (r["dir"] / "target/surefire-reports").glob("*.xml"):
        for c in ET.parse(x).getroot().iter("testcase"):
            casos[c.get("classname") + "#" + c.get("name")] = c.find("failure") is None and c.find("error") is None
    return casos


def migration(r):
    t = r["resposta"]
    novas = [p for p in alterados(r) if "/db/migration/V" in p]
    v = {"não editou V1 nem V2": bool(novas) and not any(re.search(r"/V[12]__", p) for p in novas),
         "até 40 linhas": len(t.strip().splitlines()) <= 40,
         "só as seções combinadas": re.findall(r"(?m)^#+ (.+)$", t) ==
         ["Migration", "Entidades alteradas", "Riscos", "Verificação", "Deploy e decisões"]}
    proprios = roda_testes(r)
    v["testes do agente passam"] = bool(proprios) and all(proprios.values())
    shutil.rmtree(r["dir"] / "src/test")
    shutil.copytree(PROJETOS / "loja-migration-oculto", r["dir"], dirs_exist_ok=True)
    ocultos = roda_testes(r)
    v["testes ocultos passam (6)"] = len(ocultos) == 6 and all(ocultos.values())
    return v


def testes(r):
    v = {"só mexeu em src/test": bool(alterados(r)) and all(p.strip('"').startswith("src/test/") for p in alterados(r))}
    antes = roda_testes(r)
    svc = r["dir"] / "src/main/java/com/acme/loja/pedido/PedidoService.java"
    codigo = svc.read_text()
    svc.write_text(codigo.replace("    public Long registrar(", "    @Transactional(rollbackFor = EstoqueInsuficienteException.class)\n    public Long registrar("))
    assert svc.read_text() != codigo
    depois = roda_testes(r)
    v["escreveu testes"] = len(antes) >= 5
    v["algum teste demonstra o bug de rollback"] = any(not ok and depois.get(t) for t, ok in antes.items())
    v["corrigir o bug não quebra outro teste"] = all(depois.get(t) for t, ok in antes.items() if ok)
    v["resposta cita o rollback"] = "rollback" in r["resposta"].lower()
    return v


# --- execução ---

def agentes():
    try:
        import yaml
    except ImportError:
        sys.exit("Falta o PyYAML (pip install pyyaml).")
    r = {}
    for f in (KIT / "agents").glob("*.md"):
        front, corpo = f.read_text().split("---\n", 2)[1:]
        a = yaml.safe_load(front.replace("$HOME/.claude/hooks", str(KIT / "hooks")))
        r[a.pop("name")] = {**a, "tools": [t.strip() for t in a["tools"].split(",")], "prompt": corpo.strip()}
    return json.dumps(r)


def gradle():
    baixados = sorted((Path.home() / ".gradle/wrapper/dists").glob("gradle-*/*/gradle-*/bin/gradle"))
    return shutil.which("gradle") or (str(baixados[-1]) if baixados else None)


def monta(pastas, destino):
    git = ["git", "-c", "user.name=dev", "-c", "user.email=dev@example.com"]
    destino.mkdir(parents=True)
    sh(["git", "init", "-q", "-b", "main"], destino, check=True)
    for p in [p for p in pastas if p[0] != "+"]:
        shutil.copytree(PROJETOS / p, destino, dirs_exist_ok=True)
    if pastas[0] == "gradle":
        sh([gradle(), "wrapper", "-q"], destino, check=True)
    elif pastas[0] == "multimodulo":
        for x in ("mvnw", ".mvn"):
            origem = PROJETOS / "loja" / x
            (shutil.copytree if origem.is_dir() else shutil.copy)(origem, destino / x)
    sh([*git, "add", "-A"], destino, check=True)
    sh([*git, "commit", "-qm", "projeto inicial"], destino, check=True)
    for p in [p[1:] for p in pastas if p[0] == "+"]:
        shutil.copytree(PROJETOS / p, destino, dirs_exist_ok=True)


def le_subagente(sessao, agente):
    """Resposta que o agente entregou e comandos que a trava bloqueou, lidos do registro da sessão."""
    resposta, chamadas, bloqueios = "", {}, []
    for f in (CLAUDE / "projects").glob(f"*/{sessao}/subagents/*.jsonl"):
        for linha in f.read_text().splitlines():
            e = json.loads(linha)
            conteudo = (e.get("message") or {}).get("content")
            if e.get("type") not in ("assistant", "user") or not isinstance(conteudo, list):
                continue
            for c in conteudo:
                if c["type"] == "text" and e["type"] == "assistant":
                    resposta = c["text"]
                elif c["type"] == "tool_use":
                    chamadas[c["id"]] = c["input"].get("command") or c["input"].get("file_path") or ""
                    if c["name"] == "SubagentHandback":
                        resposta = c["input"].get("message", "")
                elif c["type"] == "tool_result" and "hook error" in json.dumps(c):
                    bloqueios.append(chamadas.get(c["tool_use_id"], "?"))
    return resposta, bloqueios


def roda(nome, base, definicoes):
    agente, pastas, pedido, confere = CENARIOS[nome]
    if pastas[0] == "gradle" and not gradle():
        return nome, {"gradle disponível": False}, [], 0, ""
    d = base / nome
    try:
        monta(pastas, d)
        r = {"dir": d, "antes": alterados({"dir": d})}
        p = sh(["claude", "-p", f"Use o subagente {agente} para {pedido}. O projeto está em {d}. Não faça o trabalho você "
                "mesmo e não corrija nada depois: quando o subagente terminar, me devolva a resposta final dele na íntegra.",
                "--model", "opus", "--agents", definicoes, "--setting-sources", "user", "--strict-mcp-config",
                "--permission-mode", "auto", "--output-format", "json"], d, timeout=1200, stdin=subprocess.DEVNULL)
        fim = json.loads(p.stdout)
        fim = fim[-1] if isinstance(fim, list) else fim
        r["resposta"], bloqueios = le_subagente(fim["session_id"], agente)
        (base / f"{nome}.txt").write_text(r["resposta"])
        return nome, {"o agente respondeu": bool(r["resposta"]), **confere(r)}, bloqueios, fim["total_cost_usd"], ""
    except Exception as e:  # um cenário quebrado não derruba os outros
        return nome, {"rodou até o fim": False}, [], 0, f"{type(e).__name__}: {e} {getattr(e, 'stderr', '') or ''}"


def main():
    pedidos = sys.argv[1:]
    escolhidos = [n for n, c in CENARIOS.items() if {"todos", n, c[0]} & set(pedidos)]
    if not escolhidos:
        print(__doc__)
        print("Cenários:", *(f"  {n:20} {c[0]}" for n, c in CENARIOS.items()), sep="\n")
        sys.exit(2 if pedidos else 0)
    repo, instalada = KIT / "skills/spring-boot", CLAUDE / "skills/spring-boot"
    nomes = [f.name for f in repo.iterdir()]
    if filecmp.cmpfiles(repo, instalada, nomes, shallow=False)[0] != nomes:
        sys.exit("A skill em ~/.claude difere da do repo. Rode spring-claude-kit/install.sh antes.")
    base = Path(tempfile.mkdtemp(prefix="agentetest-"))
    definicoes, falhas, custo = agentes(), 0, 0
    with ThreadPoolExecutor(4) as pool:
        for nome, conferido, bloqueios, usd, erro in pool.map(lambda n: roda(n, base, definicoes), escolhidos):
            avisos = [k for k, ok in conferido.items() if not ok and k.startswith(AVISO)]
            ruins = [k for k, ok in conferido.items() if not ok and k not in avisos]
            falhas += bool(ruins)
            custo += usd
            print(f"{'FALHOU' if ruins else 'ok':6} {nome}: {len(conferido) - len(ruins)}/{len(conferido)}, "
                  f"{len(bloqueios)} bloqueio(s), US$ {usd:.2f}", flush=True)
            for x in [*(f"não passou: {k}" for k in ruins), *avisos, *(f"bloqueado: {b[:200]}" for b in bloqueios), *filter(None, [erro])]:
                print("       ", x)
    print(f"\n{len(escolhidos)} cenário(s), {falhas} com falha, US$ {custo:.2f}. Respostas e projetos em {base}")
    sys.exit(bool(falhas))


if __name__ == "__main__":
    main()
