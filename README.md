# 沉渊之眼 · 九门环殿

[在线预览](https://xuzhiming.github.io/abyss-gate/) · [直接进入第一人称](https://xuzhiming.github.io/abyss-gate/#walk) · [部署记录](https://github.com/xuzhiming/abyss-gate/actions/workflows/pages.yml)

Blender 5.3 场景、四向视图与 Three.js 漫游。选择「第一人称」，使用 WASD 移动，点击画面锁定鼠标，Esc 释放，Shift 加速。数字键 1–9 定位到门前，R 复位。九扇门可从两侧靠近并通过，目前不切换到外部场景。

## 网页

使用 Node.js 22。仓库的 assets 目录已包含运行所需的几何数据和渲染图，部署时无需 Blender。

```sh
npm ci
npm run build
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

打开 [本地网页](http://127.0.0.1:8080/) 或 [第一人称](http://127.0.0.1:8080/#walk)。运行 `npm run offline` 生成可单独复制的「沉渊之眼.html」。

## GitHub Pages 自动部署

每次推送到 `main`，[发布工作流](.github/workflows/pages.yml) 都会执行 `npm ci` 和 `npm run build`。九扇门的双向通行、碰撞、停留测试和模型数据校验通过后，GitHub Pages 只发布 `dist` 目录。可在 [version.txt](https://xuzhiming.github.io/abyss-gate/version.txt) 核对线上提交。切换到环视或第一人称时才下载三维模型。

## 模型

编辑「沉渊之眼.blend」后，在 macOS 运行 `zsh preview/export.sh` 更新 assets/scene.gz 和 assets/scene.json，并一同提交。重建全部渲染图和立面的流程见[设计记录](设计记录.md)，完成后可运行 `zsh preview/build.sh` 刷新全部网页资源。渲染重建脚本会覆盖同名工程，应保留手工编辑的副本。
