# Codex 额度 · 简体中文适配版

这是第三方应用 [Codex Usage Android v0.1.21](https://github.com/guberm/Codex-Usage-Android/releases/tag/v0.1.21) 的独立中文构建。上游代码为 [7d3fdece](https://github.com/guberm/Codex-Usage-Android/tree/7d3fdece3ae019e1d313e1c64d96c3b19c97d862)，原作者 Michael Guber，授权见 LICENSE。此版本由本次汉化单独签名，未经上游作者或 OpenAI 发布或背书。

## 下载

[下载简体中文 APK（1.04 MiB）](https://github.com/xgxzxz/Codex-Usage-Android-zh-CN/releases/download/v0.1.21-zh.1/Codex-Usage-zh-CN-v0.1.21.apk) · [版本说明和校验文件](https://github.com/xgxzxz/Codex-Usage-Android-zh-CN/releases/tag/v0.1.21-zh.1)

支持 Android 8.0 及以上版本，可与英文版共存。仓库提供汉化脚本、核验脚本和说明，完整的 Kotlin 源码见上游项目。

## 在手机上使用

1. 打开 Codex-Usage-zh-CN-v0.1.21.apk，核对应用名「Codex 额度」，按安卓安装页面提示操作。可保留英文版。若系统拦截安装，请先核对包名与校验值。
2. 打开中文版，点「使用 ChatGPT 登录」。两个版本独立保存数据。请只在自己发起登录后，在浏览器中核对 OpenAI 授权页面和权限。不要把登录码发给别人。外部登录页、系统弹窗及个别底层错误可能仍为英文。
3. 点「立即刷新」可更新显示。「重置额度」在确认后会消耗一次可用的手动重置机会，无法撤销。
4. 可在中文版中单独添加桌面小组件和快捷开关。状态栏百分比的显示取决于系统支持和通知权限。如果保留两个版本同时登录，可能收到重复通知。

## 修改范围

应用 ID 为 `app.local.codexusage.zh`，版本为 `0.1.21-zh.1`。英文原版更新不会覆盖此版本。应用内文案固定为简体中文。原有登录方式、权限、网络地址、额度请求和重置逻辑保持不变。日期采用中文区域格式，使用系统时区。

对照上游 Kotlin 源码，在原项目发布的 APK 中替换界面文案和区域设置，更新小组件布局、应用 ID 和内部动作名称。文件内包含 137 处程序文案改动和 4 处日期区域改动。小组件采用两栏及自适应字号。APK 内附 assets/NOTICE.txt。

## 核验

以下为交付文件的 SHA-256。重建时的压缩时间戳和签名不同，整个 APK 的摘要也会不同。

| 对象 | SHA-256 |
| --- | --- |
| 原版 v0.1.21 APK | `98aef35ead9fadc56fc6fe26d7367c88a3925f62cc3c8edee3678872feb6b8ad` |
| 中文版 APK | `f61b7e28e89c92527c752a47e8e55011ad8b8d4661a44946874303997531cebd` |
| 中文版签名证书 | `ff5dbf9eabb56a5c4f93ffd6bf99a7995b2eb4dd4ad47b3fe987f0c1c2814a14` |
| Apktool 3.0.3 | `dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423` |
| uber-apk-signer 1.3.0 | `e1299fd6fcf4da527dd53735b56127e8ea922a321128123b9c32d619bba1d835` |

交付包已通过 ZIP 完整性、对齐、APK v2/v3 签名验证。将成品重新解包并运行 verify.py 后，83 个类的比对通过，保留 10 处 HTTPS 地址字面量及 3 处协议或缓存用的 reset 字段。未在安卓真机上测试启动、登录、重置或系统通知显示。

## 自行构建或复核

使用 Python 3.10 及以上版本和 Java 21。准备原版 APK、[Apktool 3.0.3](https://github.com/iBotPeaches/Apktool/releases/tag/v3.0.3) 和 [uber-apk-signer 1.3.0](https://github.com/patrickfav/uber-apk-signer/releases/tag/v1.3.0)。以下命令在解压后的目录执行。将原版文件命名为 Codex-Usage-v0.1.21.apk。工具名以示例为准。

```sh
python3 localize.py Codex-Usage-v0.1.21.apk apktool.jar localized-unsigned.apk
```

脚本在构建前检查原版 APK 和 Apktool 的 SHA-256。输出为未签名文件。自行构建请用自己的密钥，签名工具会提示输入口令。签名密钥不同的构建无法直接覆盖安装。

```sh
java -jar uber-apk-signer-1.3.0.jar -a localized-unsigned.apk --ks own.p12 --ksAlias localzh -o signed
```

要检查交付的安装包，将它与原版放入当前目录后执行以下命令。original 和 translated 应是尚未创建的目录。

```sh
java -jar uber-apk-signer-1.3.0.jar -a Codex-Usage-zh-CN-v0.1.21.apk -y --verifySha256 ff5dbf9eabb56a5c4f93ffd6bf99a7995b2eb4dd4ad47b3fe987f0c1c2814a14
java -jar apktool.jar d -o original Codex-Usage-v0.1.21.apk
java -jar apktool.jar d -o translated Codex-Usage-zh-CN-v0.1.21.apk
python3 verify.py original translated
```

verify.py 仅对比解包后的清单、资源标识、部分资源和程序指令。签名校验需单独执行。汉化脚本只适用该原版二进制文件。下载的其他版本即使名称相同也应先核对摘要。
