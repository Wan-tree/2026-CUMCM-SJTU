# CUMCM 2026 Git 与 GitHub 团队协作说明


## 1. 协作原则

1. GitHub 仓库必须始终保持 **Private**。
2. 只邀请本队正式参赛队员，不邀请指导教师、队外同学或其他人员参与比赛期间的仓库协作。
3. 不创建公开 Fork，不把赛题、论文、数据和代码发布到 Issue、Discussion、公开 Gist 或其他公开平台。
4. `main` 分支始终保持可编译、可运行；日常工作在独立分支完成。
5. 每次提交只处理一个明确任务，禁止多人同时直接修改 `main`。
6. 合并前至少由另一名队员检查代码、数据、公式和论文结果。
7. 不提交密码、API Key、Token、Cookie、个人路径或身份信息。
8. 最终 PDF 和支撑材料由项目脚本统一生成，不手工拼接多个版本。

## 2. 推荐分工

| 角色 | 主要工作 |
|---|---|
| 集成人员 | 管理 `main`、合并分支、编译论文、生成最终提交文件 |
| 建模与代码人员 | 模型推导、程序、参数实验、结果复现 |
| 数据与论文人员 | 数据处理、图表、参考文献、论文文字和校对 |

当前正文集中在 `main.tex`。为减少冲突，建议只由集成人员直接整理 `main.tex`；其他队员重点修改 `support/code/`、`support/data/`、`support/result/` 和 `figs/`，或者在自己的分支提交论文段落后交由集成人员合并。

## 3. 第一次建立私人仓库

先在 GitHub 创建一个 **Private repository**，不要同时生成 README 或 `.gitignore`。

先按第 4 节在项目根目录创建 `.gitignore`，避免把 `main.pdf`、编译缓存和暂存目录放入第一次提交。

第一次使用 Git 的队员还应设置自己的提交身份：

```bash
git config --global user.name "你的 GitHub 昵称"
git config --global user.email "你的 GitHub 邮箱"
```

然后在本项目根目录运行：

```bash
git init
git add .
git commit -m "chore: initialize CUMCM template"
git branch -M main
git remote add origin git@github.com:OWNER/REPOSITORY.git
git push -u origin main
```

将 `OWNER/REPOSITORY` 替换为真实仓库地址。

其他队员克隆：

```bash
git clone git@github.com:OWNER/REPOSITORY.git
cd REPOSITORY
latexmk main.tex
python3 tools/preflight.py --template
```

每位队员都应在正式比赛前确认可以拉取、提交、推送和编译。

## 4. 推荐的 `.gitignore`

仓库保存源文件，不保存编译缓存和最终提交暂存目录：

```gitignore
.DS_Store
Thumbs.db
__pycache__/
*.py[cod]
.venv/
.env

*.aux
*.bbl
*.bcf
*.blg
*.fdb_latexmk
*.fls
*.lof
*.log
*.lot
*.out
*.run.xml
*.synctex.gz
*.toc
*.xdv

/main.pdf
/submission/
/support/AI工具使用详情.pdf
```

不要使用 `*.pdf`，否则会误忽略 `figs/` 中需要版本管理的 PDF 图片。

## 5. 分支和提交命名

推荐分支：

```text
paper/abstract
paper/problem-analysis
model/question-one
code/preprocess
code/optimization
data/external-data
fig/result-comparison
fix/pdf-overflow
```

推荐提交前缀：

```text
paper: 论文内容
model: 模型和推导
code: 程序
data: 数据
fig: 图表
fix: 修复
test: 验证
chore: 配置和整理
```

示例：

```bash
git commit -m "model: add constraints for question two"
git commit -m "code: implement sensitivity analysis"
git commit -m "paper: update conclusions from validated results"
```

不要使用“update”“修改”“最新版”“final2”等含义不清的提交信息。

## 6. 每个任务的标准开发流程

### 6.1 获取最新主分支

```bash
git switch main
git pull --ff-only origin main
```

### 6.2 创建任务分支

```bash
git switch -c code/preprocess
```

### 6.3 修改和检查

```bash
git status
git diff
```

论文相关修改应编译：

```bash
latexmk main.tex
```

程序修改应实际运行，例如：

```bash
python3 support/code/main.py
```

### 6.4 精确提交文件

先查看状态，再只添加本任务文件：

```bash
git status
git add support/code/preprocess.py
git add support/requirements.txt
git commit -m "code: add reproducible preprocessing pipeline"
```

不建议习惯性使用 `git add .`，以免加入缓存、旧结果或个人文件。

### 6.5 推送并创建 Pull Request

```bash
git push -u origin code/preprocess
```

在 GitHub 创建 Pull Request，说明：

- 修改目的；
- 修改了哪些文件；
- 如何运行；
- 结果是否改变；
- 是否同步更新论文、附录和支撑材料列表。

由另一位队员审查，通过后合并到 `main`。不要直接向 `main` 强制推送。

### 6.6 合并后同步

```bash
git switch main
git pull --ff-only origin main
git branch -d code/preprocess
```

然后重新编译和检查：

```bash
latexmk main.tex
python3 tools/preflight.py --template
```

开发阶段可以使用 `--template`；正式提交前必须运行不带该参数的严格检查。

## 7. 合并前检查原则

每个 Pull Request 至少确认：

- 程序可以运行；
- 结果与论文中的数字一致；
- 单位、变量名和参数一致；
- 没有绝对用户路径；
- 没有账号、密码、密钥和身份信息；
- 新增代码已经加入论文附录；
- 新增支撑材料已经加入 `\SupportFile` 列表；
- 删除文件时同步删除附录引用；
- `main.pdf` 可以正常生成；
- 没有中文空白、图表越界和未定义引用。

必须保持以下四者一致：

```text
实际运行的代码
= support/code/ 中的代码
= PDF 附录中的完整代码
= 最终支撑材料中的代码
```

## 8. 处理合并冲突

出现冲突时先运行：

```bash
git status
```

打开冲突文件，查找：

Git 会插入三组标记，分别表示“当前版本开始”“两个版本分界”和“传入版本结束”。编辑器通常会将这些标记高亮，并提供逐块处理按钮。

与相关队员确认两边修改，手工整理正确内容并删除冲突标记，然后：

```bash
git add 冲突文件
git commit
```

如果还没有开始处理，可以取消本次合并：

```bash
git merge --abort
```

不要在不理解内容的情况下直接“全部接受当前版本”或“全部接受传入版本”，尤其是 `main.tex`、模型代码和结果文件。

## 9. 临时保存、撤销和恢复

临时保存未完成修改：

```bash
git stash push -u -m "wip: unfinished experiment"
git stash list
git stash apply stash@{0}
```

查看历史：

```bash
git log --oneline --graph --decorate --all
git show --stat HEAD
```

撤销已经共享的错误提交：

```bash
git revert 提交哈希
```

查找误删或丢失的提交：

```bash
git reflog
```

共享的 `main` 分支不要使用：

```bash
git reset --hard
git push --force
```

发生问题时先复制整个项目作为备份，再进行恢复操作。

## 10. GitHub 仓库设置建议

为 `main` 开启 Branch protection：

- 合并前必须通过 Pull Request；
- 至少需要一名队员审查；
- 禁止 Force Push；
- 禁止删除 `main`；
- 有自动检查时，要求检查通过后才能合并。

仓库安全要求：

- 始终保持 Private；
- 所有成员启用双因素认证；
- 定期检查 Collaborators；
- 不使用公开 GitHub Actions 日志输出数据；
- 不把密钥写进仓库；
- 不公开 Issue、Discussion、Gist 或 Release；
- 不允许队外人员查看或参与。

## 11. 文件协作注意事项

### `main.tex`

- 尽量由一人集成；
- 不要多人同时大范围调整格式；
- 不要在最后一天重构文档结构；
- 修改后必须查看 PDF，不能只看源码。

### 代码

- 使用相对路径；
- 固定随机种子；
- 在 `support/environment.txt` 中写明运行方法；
- 在 `support/requirements.txt` 中写明依赖；
- 每个关键结果都应能从程序复现。

### 数据和结果

- 自主查阅的数据放入 `support/data/`；
- 必要结果放入 `support/result/`；
- 赛题原始附件不重复提交；
- 不手工篡改结果文件以迎合论文；
- 大型二进制文件指定一名负责人，避免多人同时修改。

### 图片

- 图片放入 `figs/`；
- 图应尽量由代码生成；
- 保存生成图片的代码和必要数据；
- 图片中不能出现学校、姓名、账号或电脑路径。

## 12. 每次合并后的项目检查

```bash
git status
latexmk main.tex
python3 tools/preflight.py --template
```

临近提交时改为：

```bash
git status
latexmk main.tex
python3 tools/preflight.py
```

严格检查必须显示：

```text
Preflight: PASSED
```

自动检查不能替代实际运行程序和逐页查看 PDF。

## 13. 最终版本冻结与提交

### 13.1 合并最终代码

```bash
git switch main
git pull --ff-only origin main
git branch --no-merged main
```

人工判断尚未合并的分支是否需要进入最终版本。

### 13.2 最终编译和严格检查

```bash
latexmk main.tex
python3 tools/preflight.py
```

### 13.3 建立最终源码提交和标签

```bash
git status
git add 经过确认的具体文件
git commit -m "release: freeze final submission source"
git tag -a submission-2026-final -m "source used for official submission"
git rev-parse HEAD
```

记录最后一条命令输出的源码提交哈希。

### 13.4 生成提交文件

```bash
python3 tools/stage_submission.py
```

生成：

```text
submission/参赛论文.pdf
submission/support_materials/
```

`stage_submission.py` 会删除并重建 `submission/`，不要在旧目录中保存唯一文件。

使用 WinRAR 将 `support_materials/` 内部的内容压缩成 ZIP 或 RAR。不要提交：

- `.git/`；
- Git 提交历史；
- 整个项目；
- `submission/README.txt`；
- LaTeX 缓存；
- 旧 PDF；
- 与论文无关的文件。

### 13.5 MD5 后冻结

官方客户端生成并上传最终 MD5 后：

- 不再修改源码；
- 不再重新编译 PDF；
- 不再运行暂存脚本；
- 不再重新压缩支撑材料；
- 不打开最终文件后保存；
- 不接受新的 Pull Request；
- 不用云盘或软件自动优化最终文件。

上传的文件必须与系统中登记 MD5 的文件完全一致。

## 14. 禁止事项

- 禁止将仓库改为 Public；
- 禁止邀请队外人员进入仓库；
- 禁止让指导教师在比赛期间提供选题、模型或论文修改意见；
- 禁止提交密钥、密码和个人隐私；
- 禁止在源码、图片、文件名和文档属性中出现参赛身份信息；
- 禁止把 `.git/` 或整个项目放入支撑材料；
- 禁止直接覆盖他人修改来解决冲突；
- 禁止对共享 `main` 强制推送；
- 禁止提交未经运行验证的程序和结果；
- 禁止在 MD5 冻结后修改最终文件。

## 15. 常用命令速查

```bash
# 查看状态和修改
git status
git diff
git diff --staged

# 获取主分支
git switch main
git pull --ff-only origin main

# 创建任务分支
git switch -c code/task-name

# 精确提交
git add 具体文件
git commit -m "code: describe the change"

# 推送分支
git push -u origin code/task-name

# 查看历史
git log --oneline --graph --decorate --all

# 取消尚未完成的合并
git merge --abort

# 撤销共享提交
git revert 提交哈希

# 编译与检查
latexmk main.tex
python3 tools/preflight.py
python3 tools/stage_submission.py
```

## 16. 团队最终检查表

- [ ] 学校允许使用私人仓库的通知或答复已保存；
- [ ] 仓库始终为 Private；
- [ ] 只有本队队员有访问权限；
- [ ] `main` 已开启分支保护；
- [ ] 每个任务使用独立分支和 Pull Request；
- [ ] 所有代码能够实际运行；
- [ ] 论文数值与代码结果一致；
- [ ] 附录代码与支撑材料代码一致；
- [ ] 没有密钥、绝对路径或身份信息；
- [ ] `python3 tools/preflight.py` 显示 `PASSED`；
- [ ] 已建立最终源码提交和标签；
- [ ] 最终文件由 `stage_submission.py` 生成；
- [ ] 支撑材料中不含 `.git/` 和项目工作文件；
- [ ] 最终 PDF 和压缩包均不超过 20 MB；
- [ ] MD5 后没有再修改最终文件；
- [ ] 上传成功状态和最终文件已经备份。
