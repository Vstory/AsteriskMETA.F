# fork_edits —— 构建期注入的 fork 显示身份

上游 `Asterisk4Magisk/AsteriskMETA` 与 main 逐字一致，fork 定制只在构建期改写 CI 工作区：
`.github/workflows/build-ci-release.yml` 在 Gradle 之前调用本目录脚本，源码一行都不落库。

```bash
python3 .github/fork_edits/scripts/ci-fork-identity.py            # 改写工作区
python3 .github/fork_edits/scripts/ci-fork-identity.py --dry-run  # 只验锚点，不改文件
```

## 注入内容（显示名 `AsteriskMETA.F`）

| 文件 | 改动 |
| --- | --- |
| `app/src/main/res/values/strings.xml` · `values-zh-rCN/strings.xml` | `app_name` → `AsteriskMETA.F`（桌面图标名、manifest 三处 `android:label`） |
| 同上 | 新增 `about_fork_repository`（关于页入口文案，按字母序插在 `about_join_telegram` 前） |
| `app/src/main/kotlin/features/about/AboutComponents.kt` | 关于页顶部大字与关于页图标的 `contentDescription` 用 `ForkProjectName`；「其他」分组新增一行指回 fork 仓库的入口，插在「在 GitHub 查看源码」上面 |
| `app/src/main/kotlin/engine/vpn/VpnMihomoConfig.kt` | `sessionName` → `AsteriskMETA.F`（系统 VPN 弹窗 / 网络详情里的会话名） |

## 刻意不动

- HTTP `User-Agent`：`ProjectInfo.PROJECT_NAME` 保持上游 `AsteriskMETA`，只换关于页的引用。
- 产物名与 release 资产名：前缀 `EXPECT_LABEL=AsteriskMETA.F`，与 APK 里 `application-label` 的期望值 `EXPECT_APP_LABEL` 同值；release tag 仍是 `v<版本>-r<yymmdd>.<hhmm>.<短号>`（不含应用名）。
- 包名 `org.asterisk.zcc.ameta`、versionName 注入、签名。

## 锚点漂移

每条改动都带命中数断言，注入后还要扫一遍 `FORBIDDEN` 里必须消失的上游字面量；
任一条不符就 `::error::` 失败 —— 不会出现「改成功但没改到」的静默构建。
上游改了这些文件后，先跑 `--dry-run`，按新源码调整锚点。
