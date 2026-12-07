# Detecção de força bruta em logs de autenticação

Projeto defensivo para o bootcamp Santander – Cibersegurança do Zero à Prática (DIO).

## Objetivo e escopo

Esta é uma adaptação **documental e defensiva** do desafio. O objetivo é reconhecer sinais de adivinhação de senhas em eventos de autenticação e discutir medidas de prevenção para FTP, aplicações web e SMB. O programa lê um arquivo CSV sintético, sem fazer conexões. Não foram usados Kali, Medusa ou contas reais, nem executados ataques.

## Estudo dos padrões

- **Força bruta:** muitas tentativas contra uma conta. Uma sequência de falhas em janela curta é um sinal, não uma prova de comprometimento.
- **Password spraying:** poucas falhas em várias contas podem se destacar quando os eventos são correlacionados pela origem e pelo período.
- **Credential stuffing:** reutilização de credenciais vazadas. Pode parecer um login comum; MFA e verificação contextual ajudam na defesa.

## Experimento reproduzível

O detector agrupa contas por serviço e emite alerta quando o grupo chega a cinco falhas consecutivas em até 60 segundos. Um sucesso encerra a sequência; falhas fora da janela deixam de contar. O limiar é didático e configurável, não uma recomendação universal. Requer Python 3.10 ou superior, sem dependências externas.

~~~sh
python detector.py logs_exemplo.csv
python -m unittest -v
~~~

No Windows, use `py` no lugar de `python` se for necessário.

**Resultado observado:** 8 eventos sintéticos e 1 alerta. O alerta ocorreu no segundo 29, na quinta falha de `conta_demo_a` no serviço web. A falha isolada em FTP e a sequência de uma falha seguida de sucesso em SMB não dispararam alerta. Cinco testes automatizados verificaram a amostra, a expiração da janela, o efeito do sucesso, o isolamento entre serviços e contas e a fronteira da janela.

Confira `resultado_exemplo.json` e `testes.txt` para ver as saídas geradas. O limiar não identifica necessariamente ataques distribuídos ou lentos. Em produção, a análise precisaria considerar origens agregadas, horários e padrões normais. Evite guardar senhas, tokens ou dados desnecessários nos logs.

## Mitigações propostas

| Serviço | Controles defensivos |
|---|---|
| FTP | Desativar se for dispensável; preferir SFTP quando houver necessidade de transferência. Restringir a exposição e monitorar autenticações. |
| Web | Limitar tentativas por conta e por origem, aplicar atraso progressivo e adotar MFA, preferencialmente resistente a phishing. |
| SMB | Restringir o acesso a redes autorizadas, limitar privilégios e centralizar os eventos de autenticação para correlacionar falhas. |

## Referências

- [NIST SP 800-63B-4: Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
