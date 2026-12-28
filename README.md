# 我的 TVBox 源仓库

这是一个可以直接用的 TVBox 配置仓库模板：把文件推到 GitHub，拿到配置链接，填进 TVBox 就行。

> 当前仓库：<https://github.com/JulianLin829/tvbox>
>
> 推荐用 jsDelivr 地址（raw 在当前网络有时会超时）：  
> 单仓：`https://cdn.jsdelivr.net/gh/JulianLin829/tvbox@main/tvbox.json`  
> 影视TV 多仓：`https://cdn.jsdelivr.net/gh/JulianLin829/tvbox@main/index.json`  
> 影视仓多仓：`https://cdn.jsdelivr.net/gh/JulianLin829/tvbox@main/storehouse.json`
>
> raw 备用：  
> 单仓：`https://raw.githubusercontent.com/JulianLin829/tvbox/main/tvbox.json`  
> 影视TV 多仓：`https://raw.githubusercontent.com/JulianLin829/tvbox/main/index.json`  
> 影视仓多仓：`https://raw.githubusercontent.com/JulianLin829/tvbox/main/storehouse.json`

- 单仓：`tvbox.json`
- 多仓入口：`index.json`（FongMi / 影视TV）和 `storehouse.json`（影视仓）
- 直播源：`live/live.txt`
- 演示源：`spider/demo.js` + `demo.json`（仅用于验证链路）
- 检查脚本：`scripts/check.py`，提交前可以本地运行检查

> 只放你自己拥有、或者已经获得授权的内容。仓库是公开的，等于把配置地址公开了；不要放别人的付费接口、登录 Cookie 或密钥。

## 文件说明

| 文件 | 用途 |
| --- | --- |
| `tvbox.json` | 你的主配置。点播 `sites` 先留空，直播 `lives` 指向 `live/live.txt` |
| `demo.json` | 演示用配置，里面挂了一个 QuickJS 爬虫 |
| `spider/demo.js` | 演示爬虫：3 个公开开放视频，用来验证“分类→详情→播放” |
| `live/live.txt` | 直播列表（TXT 格式） |
| `index.json` | `urls` 多仓入口，适合 FongMi / 影视TV |
| `storehouse.json` | `storeHouse` 多仓入口，适合影视仓 |
| `scripts/check.py` | 本地检查 JSON、站点和直播列表 |
| `scripts/setup.py` | 把 `YOUR_GITHUB_USER` 等占位符换成真实地址 |

## 快速开始：先跑通一条链路

### 第 1 步：建 GitHub 仓库

1. 打开 <https://github.com/new>，登录你的 GitHub 账号。
2. Repository name 填 `tvbox`（也可以换成别的）。
3. 选 **Public**。
4. 不要勾选 “Add a README file”，直接点 **Create repository**。

### 第 2 步：把文件推上去

三种方式，选一种：

**方式 A：在这个 DSH 环境里用 Git 推（手机上也最方便）**

先装好仓库文件（本模板已放在 `/sdcard/Download/DSH-Go/tvbox-repo`，也打包成 `tvbox-repo.zip`），然后：

```bash
cd /root/workspace/tvbox-repo
git init -b main
git add .
git commit -m "init tvbox repo"
git remote add origin https://github.com/你的用户名/tvbox.git
git push -u origin main
```

首次推送会要求登录 GitHub。推荐用 GitHub 的登录授权（不要直接把密码或 Token 发到聊天里）。

**方式 B：GitHub 网页上传**

在仓库页面点 **Add file → Upload files**，把本仓库的文件和文件夹拖进去（电脑上记得选文件夹，保留 `live/`、`spider/` 这些目录）。手机浏览器不太适合传文件夹。

**方式 C：电脑上用 Git**

```bash
git clone https://github.com/你的用户名/tvbox.git
# 把本模板里的全部文件复制进这个目录
cd tvbox
git add .
git commit -m "init tvbox repo"
git push
```

### 第 3 步：生成真实地址

在仓库目录里运行：

```bash
python3 scripts/setup.py --user 你的GitHub用户名 --repo tvbox
```

它会自动把 `index.json`、`storehouse.json` 里的占位符替换掉，并打印你需要填进 TVBox 的链接。然后检查一遍：

```bash
python3 scripts/check.py
```

看到 `结果：通过` 就好了。没有 ERROR 的话，提交并推送：

```bash
git add .
git commit -m "set repo links"
git push
```

> 如果仓库名不是 `tvbox`，把命令里的 `--repo tvbox` 和远程地址一起改掉。

> 当前这个仓库已经生成好，直接看第 4 步即可。

### 第 4 步：填进 TVBox

先确认客户端：

**TVBox 原版 / 影视仓（单仓）**  
设置里找到「配置地址 / 点播配置」，填：

```
https://cdn.jsdelivr.net/gh/JulianLin829/tvbox@main/tvbox.json
```

**影视TV（FongMi）多仓**  
设置里填「配置地址 / 仓库地址」：

```
https://cdn.jsdelivr.net/gh/JulianLin829/tvbox@main/index.json
```

**影视仓多仓**  
如果客户端里有「多仓 / 仓库」入口，填：

```
https://cdn.jsdelivr.net/gh/JulianLin829/tvbox@main/storehouse.json
```

填完保存，重新加载配置或重新打开 App。`tvbox.json` 的 `sites` 现在是空的，所以首页暂时没有点播内容；直播会有两个公开测试流。

如果 jsDelivr 打不开，把地址里的 `cdn.jsdelivr.net/gh/JulianLin829/tvbox@main` 换成 `raw.githubusercontent.com/JulianLin829/tvbox/main`。也可以开启 GitHub Pages：仓库 **Settings → Pages → Deploy from a branch → main / (root)**，几秒后就能用：

```
https://你的用户名.github.io/tvbox/tvbox.json
```

## 开始加你自己的源

### 1）加 JAR 爬虫站点（原版 TVBox / 影视仓最常见）

```json
{
  "spider": "https://example.com/spider.jar",
  "sites": [
    {
      "key": "my_jar",
      "name": "我的线路",
      "type": 3,
      "api": "csp_MySpider",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": ""
    }
  ]
}
```

- `spider` 可以放全局 JAR；单个站点也可以用自己的 `jar` 字段覆盖。
- `key` 在整个配置里不能重复。
- `api` 里的 `csp_MySpider` 要和你 JAR 里的类名对上。

### 2）加 CMS / JSON 接口站点

```json
{
  "key": "my_cms",
  "name": "我的JSON线路",
  "type": 1,
  "api": "https://example.com/api.php/provide/vod/",
  "searchable": 1,
  "quickSearch": 1
}
```

`type: 1` 一般用于 CMS JSON 接口；`type: 0` 是 XML 接口。

### 3）加 QuickJS 站点

```json
{
  "key": "my_js",
  "name": "我的JS线路",
  "type": 3,
  "api": "./spider/my.js",
  "searchable": 1,
  "quickSearch": 1
}
```

需要一个能运行 QuickJS 的客户端（影视TV / FongMi，并安装 QuickJS 模块），把 `my.js` 放进 `spider/`。`./` 的相对路径以配置文件所在位置为准。

### 4）加直播

直接编辑 `live/live.txt`：

```text
央视频道,#genre#
CCTV-1,https://example.com/cctv1.m3u8
CCTV-2,https://example.com/cctv2.m3u8

卫视频道,#genre#
某卫视,https://example.com/satellite.m3u8
```

规则：`分组名,#genre#` 开始一个分组；下面是 `频道名,播放地址`；空行随意。多个地址可以用 `#` 分隔，例如：

```text
CCTV-1,https://a.example/1.m3u8#https://b.example/1.m3u8
```

也可以在 `tvbox.json` 的 `lives` 里再添加一路直播配置：

```json
{
  "name": "我的直播",
  "type": 0,
  "url": "https://example.com/live.txt",
  "playerType": 1
}
```

## 多仓怎么加线路

`index.json` 只是“菜单”，里面每一项指向一个完整配置。多仓会默认加载第一项；现在第一项 `自用线路` 的 `sites` 还是空的，想先看效果可以切换到 `演示线路`（需影视TV + QuickJS）。

以后你可以新建 `tvbox2.json`、`tvbox3.json`，再在 `index.json` 的 `urls` 里加一行：

```json
{
  "name": "备用线路",
  "url": "https://raw.githubusercontent.com/你的用户名/tvbox/main/tvbox2.json"
}
```

影视仓的 `storehouse.json` 同理，字段是 `sourceName` / `sourceUrl`。

改完推上去，在电视端重新加载仓库地址；如果客户端有缓存，清一下该配置或重开 App。

## 演示线路（可选）

`demo.json` 用 `spider/demo.js` 返回 3 个公开开放视频：

- 《大雄兔 Big Buck Bunny》全片（CC BY 3.0）
- 《辛特尔 Sintel》预告片（CC BY 3.0）
- 《花 Flower》短片（CC0）

它的用途只有一个：验证“配置能读取、爬虫能运行、点进去能播放”。

前提：客户端是影视TV（FongMi）并装了 QuickJS 模块。原版 TVBox / 影视仓通常不支持 `./demo.js` 这种 QuickJS 站点，这种情况下演示线路会打不开，属于正常现象，把 `demo.json` 从 `index.json` 里删掉即可。

## 验证

改完配置后，建议先运行：

```bash
python3 scripts/check.py
```

目前模板没有附带 GitHub Actions；手动运行上面这条已经够用。如果以后想每次 push 自动检查，再给 GitHub 授权 `workflow` 权限并添加 Actions 即可。

检查内容：

- 4 个 JSON 文件是否是合法 JSON
- `sites` 的 `key` 是否重复、必填字段是否为空
- `type: 3` 的本地 `.js` / `.py` / `.jar` 文件是否存在
- `lives` / 直播 TXT 是否能解析
- 多仓入口的字段和占位符

`YOUR_GITHUB_USER` 这类占位符只会在检查里提示，不影响其他错误；运行过 `setup.py` 后就会消失。

## 更新和缓存

改完配置后：

1. `git add . && git commit -m "update" && git push`
2. 在电视端重新加载配置（不同客户端菜单名不同：重新加载、刷新配置、切换线路再切回来）。
3. 还不行就重启 App，或等几分钟缓存过期。

- GitHub raw 一般几分钟内更新。
- jsDelivr 缓存更久，可以在浏览器打开下面的地址手动清缓存（把用户名和路径换成你的）：

  ```
  https://purge.jsdelivr.net/gh/你的用户名/tvbox@main/tvbox.json
  ```

- 改了多仓入口或线路地址后，客户端如果仍然显示旧列表，需要重新填一次配置地址。

## 常见问题

**打开配置提示解析失败 / 空白**

先确认链接在浏览器里直接打开能看到 JSON，而不是 GitHub 的网页。最常见原因是填了 `https://github.com/.../blob/...`，正确地址要用 `raw.githubusercontent.com`、`cdn.jsdelivr.net` 或 Pages。再跑一下 `python3 scripts/check.py`。

**JSON 里能写注释吗？**

不能。`//`、`/* */` 和尾逗号都会导致解析失败。说明文字放进 `notice` 字段。

**首页没有点播内容**

`tvbox.json` 的 `sites` 目前是空的。按上面的示例加一个你有权使用的站点，保存并重新加载。

**演示线路打不开**

确认客户端是不是影视TV（FongMi）并且安装了 QuickJS 模块。原版 TVBox / 影视仓请用 JAR 站点。

**直播没有频道**

把 `live/live.txt` 的 raw 地址直接在浏览器打开，确认能看到文本；再确认 `tvbox.json` 的 `lives[].url` 写的是 `./live/live.txt`。原版 TVBox 的直播入口位置可能和点播设置分开。

**改了文件但电视端没变化**

缓存或客户端没有重新拉取。先强制刷新/重启，再确认分支名是 `main`，且 raw 链接和仓库里的文件名大小写一致。

## 许可和内容来源

- 模板代码可以随意改为自用。
- 演示素材：Big Buck Bunny、Sintel 来自 Blender Foundation（CC BY 3.0）；Flower 来自 MDN（CC0）；测试直播流来自公开测试服务，仅用于验证播放器。正式使用时请换成你有权使用的内容并遵守各自的许可。
- 公开仓库里的配置地址是公开的。不要把私有 Token、Cookie、付费账号信息和未授权内容放进 `ext` 或 URL。
