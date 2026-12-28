# 沉渊之眼 · 九门环殿

Blender 5.3 场景、四向视图与 Three.js 漫游。选择「第一人称」或打开 `/#walk`，使用 WASD 移动，点击画面锁定鼠标，Esc 释放，Shift 加速。数字键 1–9 定位到门前，R 复位。九扇门可从两侧靠近并通过，目前不切换到外部场景。

## 网页

使用 Node.js 22。仓库的 assets 目录已包含运行所需的几何数据和渲染图，部署时无需 Blender。

```sh
npm ci
npm run build
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

打开 [本地网页](http://127.0.0.1:8080/) 或 [第一人称](http://127.0.0.1:8080/#walk)。运行 `npm run offline` 生成可单独复制的「沉渊之眼.html」。

## 构建

`npm run build` 先运行双向通行、碰撞和停留测试，验证模型数据与索引匹配，再输出静态目录 `dist`。站点切换到环视或第一人称时才下载模型。发布仅使用 dist，其中的 version.txt 在 Cloudflare Pages 构建时记录来源提交。

## 模型

编辑「沉渊之眼.blend」后，在 macOS 运行 `zsh preview/export.sh` 更新 assets/scene.gz 和 assets/scene.json，并一同提交。重建全部渲染图和立面的流程见[设计记录](设计记录.md)，完成后可运行 `zsh preview/build.sh` 刷新全部网页资源。渲染重建脚本会覆盖同名工程，应保留手工编辑的副本。
