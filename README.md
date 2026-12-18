# 福建方块人同好会 · 官网

纯静态站，没有框架、没有构建、没有外链 CDN。部署在阿里云轻量应用服务器（华东2 上海），由 Nginx 提供服务。

## 目录

```
福建方块人同好会官网/
├─ index.html        首页
├─ about.html        关于我们（Coser、现场照片、授权）
├─ events.html       历届专区（目录页，链到下面四页）
├─ expo-1.html       第一届 · 2025.10 厦门第七届 ANE Plus
├─ expo-2.html       第二届 · 2025.11 厦门金海豚
├─ expo-3.html       第三届 · 2026.02 漳州第六届 ANE
├─ expo-4.html       第四届 · 2026.10 厦门金海豚
├─ works.html        专区作品
├─ join.html         加入我们
├─ 404.html          自定义 404 页
├─ css/style.css     全站样式
├─ js/main.js        菜单、灯箱、随机照片、页脚年份
├─ js/photos.js      随机照片清单（由脚本生成，不要手改）
├─ images/           站点图片
│   ├─ cos/          Coser 照片（cos-01.jpg ~），关于页每次随机抽 3 张
│   └─ scene/        专区现场照片（scene-01.jpg ~），关于页每次随机抽 3 张
├─ tools/            站点维护脚本
│   └─ organize_photos.py   放完新照片后跑一次：改英文名、压缩、生成缩略图、刷新清单
└─ README.md
```

## 部署

站点运行在阿里云轻量应用服务器，Nginx 直接托管静态文件。

- 站点目录：`/var/www/fjmc`
- Nginx 配置：`/etc/nginx/conf.d/fjmc.conf`
- 访问域名：`fjmc.cc`（已备案，备案号 闽ICP备2026052536号-1）

**更新流程**

1. 本地打包（排除 .git、README、tools 等非站点文件）：

   ```
   tar -czf fjmc-site.tar.gz --exclude=.git --exclude=README.md --exclude=tools "福建方块人同好会官网"
   ```

2. 上传并解压：

   ```
   scp fjmc-site.tar.gz root@服务器IP:/tmp/
   tar -xzf /tmp/fjmc-site.tar.gz -C /var/www/fjmc --strip-components=1
   ```

3. 重载 Nginx：

   ```
   nginx -t && systemctl reload nginx
   ```

> 不要把素材原图、策划案、返图一起打包上传，只传站点文件夹本身。

## 图片路径为什么不会挂

- 所有 `src` 都是**相对路径**：`images/xxx.jpg`、`css/style.css`。没有 `/images/` 这种以斜杠开头的绝对路径，也没有 `D:\` 本地路径。
- 所有文件名都是**小写英文 + 数字 + 短横线**，不含空格和中文。服务器跑在 Linux 上，大小写敏感，`Images/a.JPG` 和 `images/a.jpg` 是两个文件，所以这里统一成了一套写法。
- 整个站放在域名根目录或子目录（比如 `example.com/mc/`）都能正常显示，因为路径只认「相对当前位置」。

## Coser 和现场照片怎么加

关于页的 Coser、现场照片两个区块各显示 3 张，每次打开页面随机抽，点「换一批」重新抽，点照片放大。

1. 照片直接丢进 `images/cos/`（Coser）或 `images/scene/`（专区现场），中文名、空格、.png、.JPG 都不用管。
2. 在本文件夹运行一次：

   ```
   python tools/organize_photos.py
   ```

   它会自动：重命名为 `cos-01.jpg` / `scene-01.jpg` 这类小写英文名、长边缩到 1600px、PNG 转 JPG 压到 400KB 内、给每张原图生成 720 宽的 `xxx-sm.jpg` 缩略图、重写 `js/photos.js`。然后刷新页面即可，不用改 HTML。
3. 横竖都行，页面会裁成 3:4（Coser）和 4:3（现场）。

## 其他图

- 换单届页、作品页的图：直接用同名文件覆盖 `images/` 里的文件即可，页面不用改。
- 图集和随机照片都是「小图 + 原图」两版：
  - `scene-xx-sm.jpg` / `cos-xx-sm.jpg`：页面上显示的小图（720px 宽）
  - `scene-xx.jpg` / `cos-xx.jpg`：点开灯箱看的大图
  小图由 `tools/organize_photos.py` 自动生成，换图时只丢原图、跑一次脚本即可。
- 旧的 `g-xxx.jpg` / `g-xxx-sm.jpg` 若某处还在引用，仍需两张一起换。

## 改文案

文案都在 HTML 里，直接改文字就行，注意别把标签删了。主要位置：

- 首页首屏：`index.html` 里 `.land-top` 区块
- 群号：搜 `697412950`，全站出现的地方一起改
- 单届专区页：`expo-1.html` 到 `expo-4.html`，每届的日期、地点、活动、物料各写在各页里；目录页 `events.html` 只放大标题和一句话
- 页脚声明：每个页面底部 `footer`

## 素材来源与授权

- 图片来自同好会自己的策划案、宣传图和返图，已全部压缩转码，原图没有上传。
- 专区立牌插画、表情包小卡：已取得原作者授权，站内使用。
- 站内不含任何成员个人 QQ、手机号，联系入口只有群号。
- 页脚已注明「非官方」，与网易《我的世界》中国版、Mojang 无隶属关系。

## 维护提醒

- HTTPS 证书有效期 90 天，到期前需重新申请并替换 `/etc/nginx/ssl/` 下的证书文件，否则浏览器会提示不安全。
- 服务器到期时间、续费需留意，停机可能导致网站无法访问。
