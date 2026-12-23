# Preparação do ambiente (Windows)

Situação: **estrutura pronta no repositório; instalação e testes no Windows pendentes.**
Nada foi instalado nem alterado no seu computador.

## Passos manuais, nesta ordem
1. Instalar **Git for Windows** e **Git LFS**; depois:
```
git lfs install
git clone https://github.com/profabraaojr/street-brasil.git
```
2. Instalar o **Visual Studio 2022 (17.14 ou mais novo)** com as cargas *Desenvolvimento de jogos com C++* e
   *Desenvolvimento para desktop com C++*, incluindo um Windows 11 SDK.
3. Pelo Epic Games Launcher, instalar a **Unreal Engine 5.9** (ver `SOFTWARE_VERSIONS.md` antes).
4. Instalar o **Blender 5.0 ou mais novo** e o **Python 3.11 ou mais novo**.
5. Na raiz do repositório, auditar o computador (somente leitura):
```
powershell -ExecutionPolicy Bypass -File Tools\Validation\audit_windows.ps1
```
6. Rodar o teste final (compila, exporta e importa o modelo de teste):
```
powershell -ExecutionPolicy Bypass -File Tools\Validation\verify_env.ps1
```
7. Enviar ao assistente os arquivos `HARDWARE_AUDIT.md`, `SOFTWARE_VERSIONS.md` e
   `Documentation/Testing/VALIDATION_WINDOWS.md` (ou fazer commit deles). Eles podem conter o nome de pastas
   do seu computador; revise antes, porque o repositório é público.

As instalações exigem permissão de administrador.
