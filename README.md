# 一些诗 / Poems

Samuel Sun 的中英对照诗集，持续增订。

封面、献词、目录与逐首阅读页；支持中文、English、中英对照、字号调整和深浅色切换。作品免费阅读，支持创作完全自愿。本版仅展示文字。

在线阅读地址以仓库 **Settings → Pages → Visit site** 显示的地址为准。发布后可将该地址填入仓库右侧 **About → Website**，方便读者打开。

## 日常更新：只维护 main.tex

`main.tex` 是诗集内容的唯一来源。每次向 `main` 分支提交修改，GitHub 自动生成阅读网页并发布。无需在自己的电脑安装 Python、LaTeX 或 Git。

- **修改几个字：** 在 GitHub 打开 `main.tex` → 铅笔图标 → 修改 → **Commit changes** → **Commit directly to the main branch** → 确认提交。
- **替换整本：** 将最新完整 TeX 另存为 `main.tex`，到仓库根目录选择 **Add file → Upload files**，上传替换同名文件并提交到 `main`。
- **确认结果：** 打开 **Actions → Publish poetry** 查看本次运行。`build` 和 `deploy` 都成功后，打开原来的阅读网址查看。

修改中英正文、书名、献词，以及增删或重排诗作，都从 `main.tex` 读取。网页目录自动生成；不需要再维护一份诗目列表。自动更新保留诗行、诗节及 `\hspace` / `\PoemSpace` 留白。

这里的“自动”是生成网页和发布；英文译文仍取自稿件，不会自动翻译或改写。

## 首次上线：按顺序完成

### 1. 创建仓库

打开 <https://github.com/new>。

| 项目 | 填写 |
| --- | --- |
| Repository name | `poetry-book` |
| Description | `一些诗 / Poems — Samuel Sun 的中英对照诗集` |
| Visibility | `Public` |
| Add README | 开启 |
| License | 保持不添加 |

点击 **Create repository**。本教程使用 `main` 分支；如果你的默认分支另有名称，将工作流的 `branches: ["main"]` 改成实际分支名，以下操作也选择该分支。

公开仓库意味着 `main.tex` 源文件及提交历史可被查看。阅读网页由 GitHub Pages 提供。

### 2. 上传主体文件

解压自动发布包，打开最里面能直接看见 `main.tex` 的文件夹。

在仓库首页点击 **Add file → Upload files**，先上传下面六项；拖入文件夹时保留其内部结构：

1. `main.tex`
2. `site.json`
3. `build.py`
4. `parse_tex.py`
5. `README.md`
6. `assets` 整个文件夹

提交说明可写“上线中英诗集”，选择 **Commit directly to the main branch**，点击 **Commit changes**。

回到仓库首页应直接看见 `main.tex`、`site.json`、两个 `.py` 文件、`README.md` 和 `assets`。不要将 ZIP 文件本身当作网站上传；也不要让这些文件多包在一层文件夹里。

### 3. 开启 Pages

进入 **Settings → Pages → Build and deployment → Source**，选择 **GitHub Actions**。

本版有自己的工作流，无须选择页面推荐的 Jekyll 等模板。

### 4. 添加自动发布工作流

回到仓库首页，选择 **Add file → Create new file**。

文件名填写完整路径：

```text
.github/workflows/pages.yml
```

将本包 `.github/workflows/pages.yml` 的全部内容粘贴进去，也可以使用随包单独提供的 `pages-workflow.yml` 下载文件作为复制来源。注意 GitHub 上最终路径必须是上面那一行。

选择直接提交到 `main`，点击 **Commit changes**。这一步只做一次。

如果 `.github/workflows/pages.yml` 已经完整上传，则无需重复创建。电脑可能隐藏以点开头的文件夹；用 GitHub 的“Create new file”建立完整路径即可避开这一问题。

### 5. 等待并打开网站

点击 **Actions**，打开 **Publish poetry**，看本次运行的 `build` 和 `deploy` 是否成功。

都成功后，进入 **Settings → Pages**，点击 **Visit site**。将这个阅读网址分享给读者；仓库网址用于管理稿件。

如果还没有运行记录，可打开 **Actions → Publish poetry → Run workflow**，分支选择 `main`，再点 **Run workflow**。

### 6. 把网址放到仓库首页

回到仓库首页，点击右侧 **About** 的设置按钮，把阅读网址填入 **Website**。这是方便读者访问的可选一步。

## 怎样增加一首诗

继续使用当前 TeX 的宏格式，在最后的 `\end{document}` 之前插入完整诗作区块。下一首可用 `poem-17`，已有编号不要重复，也不要仅因重排顺序就改编号。

结构示例（占位文字须替换为你的作品）：

```tex
\clearpage
\hypertarget{poem-17}{}\pdfbookmark[0]{中文诗题 / English title}{bookmark-17}
\begin{paracol}{2}
\PoemPairTitle{中文诗题}{English title}
\PairStanza{%
  \ZHLine{中文第一行}
  \ZHLine{中文第二行}
}{%
  \ENLine{First English line}
  \ENLine{Second English line}
}
\PairDate{中文日期}{English date}
\end{paracol}
```

同一节的中文和英文行数保持一致。分节沿用 `\PairGap` 和下一个 `\PairStanza`；原有组诗的 `\PairSection` 也可继续使用。正文顺序决定网页目录顺序。

网页不使用 `\TocPair` 中手写的页码，也不读取 PDF 排版产生的分页。若你同时维护打印版，TeX 目录页码需要按打印结果另行更新。

此转换器适配当前诗集格式；更换整套 TeX 模板或加入未支持的行内命令时，需要相应调整转换器。

## 打赏设置

仅修改 `site.json`。目前没有填入真实收款资料，网页保持隐藏“支持创作”按钮。

### 已有收款页面

将 `support_url` 的空字符串换成你的真实 HTTPS 收款页面地址，然后提交。保留 JSON 的英文双引号。

### 使用收款二维码

在电脑上创建 `support` 文件夹，将二维码命名为 `wechat.png`（或其他便于识别的英文名）。在 GitHub 打开 `assets` 文件夹，选择 **Add file → Upload files**，拖入 `support` 文件夹并提交。确认最终路径为 `assets/support/wechat.png`。

再将 `site.json` 改为以下结构并提交：

```json
{
  "author": "Samuel Sun",
  "support_url": "",
  "support_qr": [
    {"label": "微信", "src": "assets/support/wechat.png"}
  ]
}
```

链接和二维码可同时使用；也可继续留空。当前只提供入口，实际收款由你填写的服务处理。

## 修改后怎样确认

1. `main.tex` 的当前内容确实已变成新稿。
2. **Actions** 最新一次 `Publish poetry` 成功。
3. 刷新阅读网址，检查刚修改的诗行或新增的目录条目。

保存到电脑本地并不会让网站自动变化；需要把改动提交到 GitHub 的 `main`。

## 更新不成功时

| 情况 | 怎么处理 |
| --- | --- |
| 找不到 Publish poetry | 检查 `.github/workflows/pages.yml` 是否在正确路径并已提交。 |
| Get Pages site / Configure Pages 报错 | 检查 **Settings → Pages → Source** 是否选择 **GitHub Actions**，然后重新运行。 |
| BUILD STOPPED | 打开红色运行记录的 **Build the reading website** 步骤，查看具体是哪首、哪处花括号或中英行数有误。 |
| 工作流变绿，页面仍是旧内容 | 先确认看的是阅读网址，再强制刷新或用新标签页打开。 |
| 修改没触发运行 | 确认修改提交到了 `main`，而不是只留在新分支或尚未合并的 Pull request 中。 |

构建失败时，这份工作流不会执行部署；已有成功发布的网页会继续使用上一版。

## 恢复上一版

打开 `main.tex` 的 **History**，找到需要恢复的版本并打开该版本文件，点击 **Raw** 复制全文。回到当前 `main` 分支的 `main.tex`，点击铅笔，替换内容并提交“恢复上一版诗稿”。

这是一次新的正常更新，网站随之恢复对应内容，提交历史仍保留。不要直接编辑历史版本的页面。

## 本地预览（可选）

如果电脑已安装 Python 3.9 或更新版本，在此文件夹执行 `python3 build.py`（Windows 可用 `py -3 build.py`），然后打开生成的 `dist/index.html`。只使用网页编辑和上传时，不需要安装这些软件。

## 文件分工

| 文件 | 用途 | 平时是否需要改 |
| --- | --- | --- |
| `main.tex` | 诗文、书名、献词、作品顺序 | 是，日常唯一稿源 |
| `site.json` | 署名、打赏入口 | 这些信息改变时 |
| `build.py`、`parse_tex.py` | 将稿件转成网页 | 通常不用 |
| `assets/` | 阅读样式和交互；可存收款二维码 | 通常不用 |
| `.github/workflows/pages.yml` | 自动生成并发布 | 首次设置后通常不用 |
| `dist/` | 自动生成的阅读网页 | 不手动改、不必上传源码仓库 |

## 版权

诗与译文保留权利。

## 操作依据

GitHub 官方文档，核对日期：2026-11-29。

- 创建仓库：<https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories>
- 上传文件：<https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository>
- Pages 发布来源：<https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site>
- 创建工作流文件：<https://docs.github.com/en/actions/get-started/quickstart>
- Pages 自定义工作流：<https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages>
- 在线编辑：<https://docs.github.com/en/repositories/working-with-files/managing-files/editing-files>
- 手动运行：<https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow>
- 文件历史与原始文本：<https://docs.github.com/en/repositories/working-with-files/using-files/viewing-and-understanding-files>
- Actions 费用：<https://docs.github.com/en/billing/concepts/product-billing/github-actions>
