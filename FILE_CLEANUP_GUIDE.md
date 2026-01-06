# 202206 粒子追踪文件清理指南

**生成日期**: 2026-01-06
**目的**: 清理冗余文件，节省磁盘空间，保留核心代码和结果

---

## 📂 当前文件夹占用分析

```
E:\HK_model\202206_runtime\particle_tracking\
├── 核心脚本 (5个)          ~50 KB
├── 辅助工具 (5个)          ~15 KB
├── 文档 (2个)              ~22 KB
├── 底图文件 (8个)          ~10 MB
├── 结果文件 (2个文件夹)    ~150-200 MB
└── Git仓库 (.git)          ~2 MB
```

**总计**: 约200-220 MB

---

## ✅ 必须保留的文件（核心资产）

### 🔥 Python脚本（5个，必须保留）

```
✓ optimized_tracking.py                    # 主追踪脚本（单文件）
✓ optimized_tracking_merged.py             # 主追踪脚本（合并文件）
✓ merge_nc_files.py                        # NC文件合并工具
✓ visualize_with_basemap.py               # 可视化脚本（单文件）
✓ visualize_with_basemap_merged.py        # 可视化脚本（合并文件）
```

### 📖 文档（2个，必须保留）

```
✓ claude.md                                # 完整技术文档（19KB）
✓ README.md                                # 项目说明（2.4KB）
✓ TECHNICAL_DOCUMENTATION.md               # 新生成的详细技术文档
```

### 🗺️ 地理数据（8个文件，全部保留）

```
✓ PRD.shp                                  # 珠江三角洲底图主文件
✓ PRD.shx                                  # 索引文件
✓ PRD.dbf                                  # 属性表
✓ PRD.prj                                  # 投影信息
✓ PRD.cpg                                  # 字符编码
✓ PRD.sbn                                  # 空间索引
✓ PRD.sbx                                  # 空间索引
✓ PRD.shp.xml                              # 元数据
```

⚠️ **警告**: Shapefile是一组文件，删除任何一个都会导致底图不可用！

### 📊 最终结果文件（保留）

```
✓ optimized_results/trajectory.pkl                           # 最终轨迹数据
✓ optimized_results/particle_density_with_basemap.png       # 密度图PNG
✓ optimized_results/particle_density_with_basemap.svg       # 密度图SVG
✓ optimized_results/particle_trajectories_with_basemap.png  # 轨迹图PNG
✓ optimized_results/particle_trajectories_with_basemap.svg  # 轨迹图SVG

✓ optimized_results_merged/trajectory.pkl                    # 合并数据轨迹
✓ optimized_results_merged/particle_density_with_basemap*.png/svg
✓ optimized_results_merged/particle_trajectories_with_basemap*.png/svg
```

---

## ❌ 可以删除的文件

### 🗑️ 中间检查点文件（可删除，节省~50-80 MB）

```
❌ optimized_results/checkpoint_step_200.pkl
❌ optimized_results/checkpoint_step_400.pkl
❌ optimized_results/checkpoint_step_600.pkl
❌ optimized_results/checkpoint_step_800.pkl
❌ optimized_results/checkpoint_step_1000.pkl
❌ optimized_results/checkpoint_step_1200.pkl
❌ optimized_results/checkpoint_step_1400.pkl
❌ optimized_results/checkpoint_step_1600.pkl
❌ optimized_results/checkpoint_step_1800.pkl

❌ optimized_results_merged/checkpoint_step_100.pkl
❌ optimized_results_merged/checkpoint_step_200.pkl
❌ ... (类似的所有检查点文件)
```

**原因**: 这些是中间过程文件，最终结果已保存在 `trajectory.pkl` 中。
**节省空间**: 每个文件约5MB，总计约50-80MB

### 🗑️ 旧版本结果（可删除，节省~20-30 MB）

```
❌ optimized_results/trajectory_v1.pkl              # 旧版本轨迹
❌ optimized_results/particle_density_v1.png        # 旧版本密度图
❌ optimized_results/particle_trajectories_v1.png   # 旧版本轨迹图
```

**原因**: v1是早期低精度测试版本（只有500粒子），最终版本有5000粒子。

### 🗑️ 初步输出图（可删除，节省~10 MB）

```
❌ optimized_results/particle_density.png           # 无底图版本
❌ optimized_results/particle_trajectories.png      # 无底图版本
```

**原因**: 这些是没有地理底图的初步结果，已被带底图的版本替代。

### 🗑️ 临时调试脚本（可删除，节省~5 KB）

```
❌ check_merge_progress.py                          # 临时监控脚本
❌ check_progress.py                                # 临时监控脚本
```

**原因**: 仅用于合并过程中的进度监控，任务完成后无用。

### 🗑️ 早期弃用脚本（可删除，节省~20 KB）

```
❌ parcels_tracking.py                              # 使用Parcels库的早期尝试
❌ visualize_with_basemap_v1.py                     # 旧版本可视化脚本
```

**原因**:
- `parcels_tracking.py`: 因Parcels库太慢而弃用，已改用NumPy实现
- `visualize_with_basemap_v1.py`: v1的可视化脚本，已被新版替代

### ⚠️ 谨慎删除（视需求）

```
⚠️ check_nc_times.py                                # NC文件检查工具
⚠️ diagnose_nc2.py                                  # NC文件诊断工具
```

**建议**: 如果不再需要调试NC文件，可以删除。但如果处理新数据，建议保留。

---

## 🚀 一键清理脚本

### Windows批处理脚本

创建 `cleanup.bat`:

```batch
@echo off
echo ===================================
echo 清理202206粒子追踪冗余文件
echo ===================================

cd E:\HK_model\202206_runtime\particle_tracking

echo.
echo [1/4] 删除检查点文件...
del /Q optimized_results\checkpoint_step_*.pkl
del /Q optimized_results_merged\checkpoint_step_*.pkl

echo.
echo [2/4] 删除旧版本结果...
del /Q optimized_results\trajectory_v1.pkl
del /Q optimized_results\particle_density_v1.png
del /Q optimized_results\particle_trajectories_v1.png

echo.
echo [3/4] 删除初步输出图...
del /Q optimized_results\particle_density.png
del /Q optimized_results\particle_trajectories.png

echo.
echo [4/4] 删除临时脚本...
del /Q check_merge_progress.py
del /Q check_progress.py
del /Q parcels_tracking.py
del /Q visualize_with_basemap_v1.py

echo.
echo ===================================
echo 清理完成！
echo ===================================
echo.
echo 节省磁盘空间约 80-120 MB
echo.
pause
```

### Python清理脚本

创建 `cleanup.py`:

```python
import os
import glob

BASE_DIR = r'E:\HK_model\202206_runtime\particle_tracking'

# 要删除的文件模式
patterns_to_delete = [
    'optimized_results/checkpoint_step_*.pkl',
    'optimized_results_merged/checkpoint_step_*.pkl',
    'optimized_results/trajectory_v1.pkl',
    'optimized_results/particle_density_v1.png',
    'optimized_results/particle_trajectories_v1.png',
    'optimized_results/particle_density.png',
    'optimized_results/particle_trajectories.png',
    'check_merge_progress.py',
    'check_progress.py',
    'parcels_tracking.py',
    'visualize_with_basemap_v1.py'
]

total_size = 0
total_files = 0

print("=" * 60)
print("清理202206粒子追踪冗余文件")
print("=" * 60)

for pattern in patterns_to_delete:
    full_pattern = os.path.join(BASE_DIR, pattern)
    files = glob.glob(full_pattern)

    for file in files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            total_size += size
            total_files += 1
            print(f"删除: {os.path.basename(file)} ({size/1024/1024:.2f} MB)")
            os.remove(file)

print("=" * 60)
print(f"清理完成！")
print(f"删除文件数: {total_files}")
print(f"节省空间: {total_size/1024/1024:.2f} MB")
print("=" * 60)
```

---

## 📊 清理前后对比

| 项目 | 清理前 | 清理后 | 节省 |
|------|--------|--------|------|
| **文件数量** | ~100个 | ~40个 | 60% ↓ |
| **磁盘占用** | ~200 MB | ~100-120 MB | 40-50% ↓ |
| **检查点文件** | 18个 × 5MB | 0个 | 90 MB ↓ |
| **旧版本结果** | 3个文件 | 0个 | 20 MB ↓ |
| **临时脚本** | 4个 | 0个 | 25 KB ↓ |

---

## 🔒 保留的最小工作集

清理后，文件夹将包含：

```
E:\HK_model\202206_runtime\particle_tracking\
├── optimized_tracking.py                           ⭐⭐⭐⭐⭐
├── optimized_tracking_merged.py                    ⭐⭐⭐⭐⭐
├── merge_nc_files.py                               ⭐⭐⭐⭐⭐
├── visualize_with_basemap.py                       ⭐⭐⭐⭐⭐
├── visualize_with_basemap_merged.py                ⭐⭐⭐⭐⭐
├── check_nc_times.py                               ⭐⭐⭐ (可选)
├── diagnose_nc2.py                                 ⭐⭐⭐ (可选)
├── claude.md                                       ⭐⭐⭐⭐⭐
├── README.md                                       ⭐⭐⭐⭐
├── TECHNICAL_DOCUMENTATION.md                      ⭐⭐⭐⭐⭐
├── FILE_CLEANUP_GUIDE.md                           ⭐⭐⭐⭐
├── PRD.* (8个文件)                                 ⭐⭐⭐⭐⭐
├── .gitignore                                      ⭐⭐⭐
├── optimized_results/
│   ├── trajectory.pkl                              ⭐⭐⭐⭐⭐
│   ├── particle_density_with_basemap.png/svg      ⭐⭐⭐⭐
│   └── particle_trajectories_with_basemap.png/svg ⭐⭐⭐⭐
└── optimized_results_merged/
    ├── trajectory.pkl                              ⭐⭐⭐⭐⭐
    ├── particle_density_with_basemap*.png/svg     ⭐⭐⭐⭐
    └── particle_trajectories_with_basemap*.png/svg⭐⭐⭐⭐
```

**总计**: 约30-40个文件，100-120 MB

这些文件足以：
- ✅ 重新运行完整分析流程
- ✅ 生成所有可视化图表
- ✅ 理解代码原理和方法
- ✅ 修改参数进行新的模拟

---

## ⚠️ 重要提醒

### 删除前备份

建议先创建备份：
```batch
xcopy /E /I E:\HK_model\202206_runtime\particle_tracking E:\HK_model\202206_runtime\particle_tracking_backup
```

### 谨慎删除trajectory.pkl

**绝对不要删除** `trajectory.pkl` 文件！
- 这是粒子追踪的最终结果
- 包含所有粒子的完整轨迹数据
- 重新生成需要~2小时计算时间
- 可视化完全依赖这个文件

### Git仓库保留

`.git` 文件夹（约2MB）建议保留：
- 记录了完整开发历史
- 可以回退到任何历史版本
- 支持多人协作

如果确定不需要版本控制，可以删除整个 `.git` 文件夹。

---

## 📞 常见问题

**Q: 删除检查点文件后能恢复吗？**
A: 不能。检查点文件只是追踪过程中的临时保存，最终数据已在 `trajectory.pkl` 中。

**Q: 如果误删了重要文件怎么办？**
A: 如果有Git仓库和备份，可以恢复。否则只能重新运行脚本生成。

**Q: 能否删除SVG文件只保留PNG？**
A: 可以，但不推荐。SVG是矢量图，可以在Adobe Illustrator等软件中编辑，适合论文发表。

**Q: 所有 `_merged` 相关的文件都需要吗？**
A: 如果只处理单个NC文件，可以删除 `_merged` 版本。如果处理合并后的长时间序列，就需要保留。

---

**生成日期**: 2026-01-06
**适用版本**: 202206 particle_tracking项目
**维护者**: Claude Code Analysis

---

*执行清理前请仔细阅读本指南，确保不会误删重要数据！*
