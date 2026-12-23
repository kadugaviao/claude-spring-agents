#!/usr/bin/env python3
"""
Confere o kit sem chamar o Claude (grátis, poucos segundos). Uso, a partir da raiz do repo:

    python3 tests/kittest.py

- prompts: frontmatter, arquivos citados e se cada comando de exemplo passa na trava do próprio agente
- install.sh: instala num HOME temporário; seu ~/.claude não é tocado
"""
import json, os, re, shutil, subprocess, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KIT = REPO / "spring-claude-kit"
AGENTES = sorted((KIT / "claude/agents").glob("*.md"))
SKILL = KIT / "claude/skills/spring-boot"
# Citados nos prompts como exemplo do que NÃO passa, ou só como nome de ferramenta.
NAO_SAO_EXEMPLO = {"find -exec", "find", "grep", "git"}


class Prompts(unittest.TestCase):
    def test_frontmatter(self):
        self.assertEqual(len(AGENTES), 4)
        for f in AGENTES:
            with self.subTest(f.name):
                front = f.read_text().split("---\n")[1]
                self.assertIn(f"name: {f.stem}\n", front)
                for campo in ("description", "tools", "model", "maxTurns"):
                    self.assertRegex(front, rf"(?m)^{campo}: \S")
                comandos = re.findall(r"(?m)^ +command: (.+)$", front)
                self.assertIn('matcher: "Bash"', front)
                if "Write" in front:
                    self.assertIn('matcher: "Edit|Write"', front)
                for c in comandos:
                    self.assertTrue(c.endswith("|| exit 2"), f"não falha fechada: {c}")
                    self.assertTrue((KIT / "claude/hooks" / re.search(r"hooks/([\w-]+\.py)", c)[1]).is_file())

    def test_arquivos_citados_existem(self):
        for f in [*AGENTES, *SKILL.glob("*.md")]:
            for nome in re.findall(r"\b(\w+\.md)\b", f.read_text()):
                with self.subTest(f"{f.name} -> {nome}"):
                    self.assertTrue((SKILL / nome).is_file() or nome == "CLAUDE.md")

    def test_comandos_de_exemplo_passam_na_trava(self):
        """Um exemplo bloqueado pela própria trava ensina o agente a errar."""
        vistos = 0
        for f in AGENTES:
            front, corpo = f.read_text().split("---\n", 2)[1:]
            hook = re.search(r"command: (.*bash-allowlist\.py.*)", front)[1].replace("$HOME/.claude", str(KIT / "claude"))
            for cmd in re.findall(r"`((?:\./mvnw|mvn|\./gradlew|gradle|find|grep|git)\b[^`]*)`", corpo):
                if cmd in NAO_SAO_EXEMPLO:
                    continue
                cmd = re.sub(r"(?<!')<[^>\s]+>", "x", cmd)  # <modulo> é lacuna; '<testsuite ...' não
                vistos += 1
                with self.subTest(f"{f.stem}: {cmd}"):
                    entrada = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": "/tmp"})
                    p = subprocess.run(["sh", "-c", hook], input=entrada, capture_output=True, text=True)
                    self.assertEqual(p.returncode, 0, p.stderr)
        self.assertGreater(vistos, 10)


class Instalador(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="kittest-"))
        self.addCleanup(shutil.rmtree, self.home)

    def instala(self, **env):
        base = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        return subprocess.run([shutil.which("bash"), str(KIT / "install.sh")], capture_output=True, text=True,
                              env={**base, "HOME": str(self.home), **env})

    def backups(self):
        return list(self.home.rglob("*.bak"))

    def test_instala_tudo_e_reinstala_sem_backup(self):
        for _ in range(2):
            p = self.instala()
            self.assertEqual(p.returncode, 0, p.stderr)
            for f in (KIT / "claude").rglob("*"):
                if f.is_file():
                    self.assertEqual((self.home / ".claude" / f.relative_to(KIT / "claude")).read_bytes(), f.read_bytes())
            self.assertEqual(self.backups(), [])
        self.assertTrue(os.access(self.home / ".claude/hooks/bash-allowlist.py", os.X_OK))

    def test_arquivo_do_usuario_ganha_backup_e_os_outros_ficam(self):
        agentes = self.home / ".claude/agents"
        agentes.mkdir(parents=True)
        (agentes / "build-runner.md").write_text("minha versão")
        (agentes / "meu-agente.md").write_text("meu")
        self.assertEqual(self.instala().returncode, 0)
        self.assertEqual([b.read_text() for b in self.backups()], ["minha versão"])
        self.assertEqual((agentes / "meu-agente.md").read_text(), "meu")

    def test_recusa_config_dir_diferente(self):
        p = self.instala(CLAUDE_CONFIG_DIR=str(self.home / "outro"))
        self.assertEqual(p.returncode, 1)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_recusa_sem_python3(self):
        bin_ = self.home / "bin"
        bin_.mkdir()
        (bin_ / "dirname").symlink_to(shutil.which("dirname"))
        p = self.instala(PATH=str(bin_))
        self.assertEqual(p.returncode, 1)
        self.assertIn("python3", p.stderr)
        self.assertFalse((self.home / ".claude").exists())


if __name__ == "__main__":
    unittest.main()
