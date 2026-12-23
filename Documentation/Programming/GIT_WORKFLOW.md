# Git
- `main` sempre utilizável (ela publica o jogo web). Trabalho maior em `feat/<tema>` com pull request.
- Commits curtos, um assunto cada: `área: o que mudou` (`blender:`, `unreal:`, `tools:`, `docs:`).
- LFS: `.uasset`, `.umap` (com trava), texturas, áudio e novos `.blend` em `Blender/Projects`.
- Fora do LFS: `.blend`, FBX e PNG já versionados e o `.glb` do jogo (o GitHub Pages não serve LFS).
  Migrar o histórico exigiria reescrevê-lo; não foi feito.
- LFS no GitHub tem cota de armazenamento e banda: confira a da sua conta antes de subir conteúdo pesado.
- Nunca versionar `Binaries`, `Intermediate`, `Saved`, `DerivedDataCache`, soluções do VS.
- Antes de editar um `.uasset`: `git lfs lock <arquivo>`.
- Repositório público: não subir ativos comprados cuja licença proíba redistribuição, nem fotos de terceiros.

```
python Tools/Python/sb_tools.py verify
```
