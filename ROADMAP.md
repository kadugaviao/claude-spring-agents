# Roadmap

Ideias para o kit, ainda não implementadas. Uma regra só entra na skill se o Claude erra sem ela: rode a tarefa sem a regra, veja o erro, escreva a regra e confirme que o erro sumiu. O Claude já acerta a maior parte sozinho, e cada linha custa tokens em toda chamada.

## Fazer primeiro

- [ ] **RabbitMQ no Boot 4.2.** `spring-boot-starter-amqp` passou a ser AMQP 1.0 genérico. Quem usa AMQP 0.9 migra para `spring-boot-starter-rabbitmq`, e os pacotes mudaram de `org.springframework.boot.amqp` para `...boot.rabbitmq`. ([notas do 4.2][n42])
- [ ] **`X-Forwarded-Prefix` ignorado por padrão no 4.2.** Atrás de proxy que usa prefixo: `server.request.header.forwarded.use-prefix=true`. `server.forward-headers-strategy` virou `server.request.header.forwarded.strategy`. ([notas do 4.2][n42])
- [ ] **401/403 fora do `@RestControllerAdvice`.** A skill manda centralizar os erros ali, mas os do filtro do Spring Security podem não passar por ele. Confirmar com um teste antes de virar regra.
- [ ] **Virtual threads e pool de conexões.** A skill sugere `spring.threads.virtual.enabled=true` sem avisar que muitas requisições simultâneas podem esgotar o pool do banco.
- [ ] **Starters renomeados no Boot 4.** `spring-boot-starter-web` virou `spring-boot-starter-webmvc`, e os de OAuth2 ganharam `security` no nome. A skill só cita os starters de teste. ([guia do 4.0][g40])
- [ ] **Migração 3 → 4 só quando pedida.** Dizer isso na skill e incluir o passo oficial que falta: subir antes para a última 3.5.x. ([guia do 4.0][g40])
- [ ] **`templates/CLAUDE.md` sugere Boot `<4.1|4.0>`.** Incluir o 4.2.

## Depois

- [ ] **Timeouts em cliente HTTP.** Exigir timeout de conexão e de leitura no `RestClient` e no `@HttpExchange`.
- [ ] **Proxy não é só `@Transactional`.** Chamada interna e método `private` também anulam `@Async`, `@Cacheable` e `@Retryable`.
- [ ] **`@Enable...` fora da classe principal.** Pôr em `@Configuration` separada, para não quebrar testes parciais como `@DataJpaTest`. ([documentação][slices])
- [ ] **`@Retryable` nativo do Spring Framework 7.** `maxRetries = 2` são 3 chamadas no total. ([documentação][resiliencia])
- [ ] **`IDENTITY` e gravação em lote.** A skill recomenda `IDENTITY`, que impede o Hibernate de agrupar inserts. Avaliar um aviso para cargas grandes.

- [ ] **Não fixar versão que o Spring Boot já gerencia**, sem motivo declarado.
- [ ] **Paginação sem contagem.** `Slice` quando o total não importa, e busca a partir do último id para páginas profundas.
- [ ] **CSRF em API stateless.** Ver se o Claude erra: um POST pode devolver 403 se o CSRF não for configurado de propósito.

## Testes e distribuição

- [ ] Medir quando a skill dispara e quando não deveria (ex.: criar projeto novo, Java sem Spring).
- [ ] Rodar `hooktest.py` e `kittest.py` no GitHub Actions a cada push.
- [ ] Usar os agentes num projeto real. Até aqui foram só os exemplos de `tests/projetos/`.
- [ ] Testar em Windows e macOS.

## Avaliado e deixado de fora

- **Manifesto de versões com linter, scripts de detecção e servidores MCP:** manutenção para um problema que não apareceu nos testes.
- **Spring Modulith, ArchUnit, NullAway, `-Werror`, cache AOT e ajustes de JVM:** decisão de cada projeto. Vão no `CLAUDE.md` dele.
- **Receitas do OpenRewrite, `@DirtiesContext`, OpenTelemetry, `PropertyMapper` e JUnit 4:** casos raros. Reavaliar se aparecerem num projeto real.
- **Criação de projeto novo:** o kit cuida de projetos existentes.

[g40]: https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide
[n42]: https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.2-Release-Notes
[slices]: https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html
[resiliencia]: https://docs.spring.io/spring-framework/reference/core/resilience.html
