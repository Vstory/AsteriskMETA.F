# fork_edits — 本 fork 自己的定制

上游没有的改动集中在这个目录，其余文件尽量与上游保持一致以利合并。

- `patches/<模块>/`：打在上游源码上的补丁。hevtun 的补丁由 `hevtun/build.gradle.kts` 在编译前与上游 `hevtun/src/main/patches` 合并后应用。
- `scripts/`：与定制有关的脚本。`verify_fork_patches.py` 在上游同步后核对补丁仍能干净打上。
