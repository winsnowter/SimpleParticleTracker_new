"""
重新生成粒子追踪可视化图，添加底图
"""

import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
import pickle
from scipy.ndimage import gaussian_filter
from scipy.interpolate import make_interp_spline
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection

# 文件路径
TRAJECTORY_FILE = r'E:\HK_model\202206_runtime\particle_tracking\optimized_results\trajectory.pkl'
SHP_FILE = r'E:\HK_model\202206_runtime\particle_tracking\PRD.shp'
OUTPUT_DIR = r'E:\HK_model\202206_runtime\particle_tracking\optimized_results'

print("=" * 60)
print("重新生成粒子追踪可视化图")
print("=" * 60)

# 加载轨迹数据
print("\n[1/3] 加载轨迹数据...")
with open(TRAJECTORY_FILE, 'rb') as f:
    data = pickle.load(f)

trajectory = data['trajectory']
source_ids = data['source_ids']
sources = data['sources']
n_particles = trajectory.shape[1]

print(f"[OK] 轨迹形状: {trajectory.shape}")
print(f"[OK] 粒子数: {n_particles}")
print(f"[OK] 时间点数: {trajectory.shape[0]}")

# 加载底图
print("\n[2/3] 加载底图...")
try:
    gdf = gpd.read_file(SHP_FILE)
    gdf_bounds = gdf.total_bounds  # [minx, miny, maxx, maxy]
    print(f"[OK] 底图范围: {gdf_bounds}")
    print(f"    经度: {gdf_bounds[0]:.4f} - {gdf_bounds[2]:.4f}")
    print(f"    纬度: {gdf_bounds[1]:.4f} - {gdf_bounds[3]:.4f}")
except Exception as e:
    print(f"[ERROR] 加载底图失败: {e}")
    gdf = None
    gdf_bounds = [113.0, 21.5, 114.5, 23.0]

# 使用自定义绘图范围
bounds = [112.7, 21.75, 114.2, 23.2]  # [minx, miny, maxx, maxy]
print(f"\n使用自定义绘图范围:")
print(f"    经度: {bounds[0]:.4f} - {bounds[2]:.4f}")
print(f"    纬度: {bounds[1]:.4f} - {bounds[3]:.4f}")

# ==================== 重新生成密度图 ====================
print("\n[3/3] 生成密度图...")

# 获取最终位置
final_pos = trajectory[-1]
valid_mask = ~(np.isnan(final_pos[:, 0]) | np.isnan(final_pos[:, 1]))
final_lons = final_pos[valid_mask, 0]
final_lats = final_pos[valid_mask, 1]

# 限制在底图范围内
in_bounds = ((final_lons >= bounds[0]) & (final_lons <= bounds[2]) &
             (final_lats >= bounds[1]) & (final_lats <= bounds[3]))
final_lons = final_lons[in_bounds]
final_lats = final_lats[in_bounds]

print(f"底图范围内的粒子数: {len(final_lons)}")

# 创建密度图
fig, ax = plt.subplots(figsize=(16, 14))

# 裁剪并绘制底图
if gdf is not None:
    # 裁剪底图到绘图范围
    gdf_clipped = gdf.cx[bounds[0]:bounds[2], bounds[1]:bounds[3]]
    gdf_clipped.plot(ax=ax, color='lightgray', edgecolor='black', linewidth=0.8, alpha=0.6, zorder=1)

# 2D直方图 - 使用底图范围
lon_bins = np.linspace(bounds[0], bounds[2], 200)
lat_bins = np.linspace(bounds[1], bounds[3], 200)

H, xedges, yedges = np.histogram2d(final_lons, final_lats, bins=[lon_bins, lat_bins])
H_smooth = gaussian_filter(H.T, sigma=2)

# 绘制密度
im = ax.imshow(
    H_smooth,
    extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]],
    origin='lower',
    cmap='hot',
    aspect='auto',
    alpha=0.7,
    zorder=2
)

# 标记排放口 - 使用不同颜色的圆点
source_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']  # 5种颜色
for idx, source in sources.iterrows():
    ax.scatter(
        source['longitude'],
        source['latitude'],
        c=source_colors[idx % len(source_colors)],
        s=200,
        marker='o',
        edgecolors='white',
        linewidths=2.5,
        label=source['Point'],
        zorder=10
    )
    ax.annotate(
        source['Point'],
        (source['longitude'], source['latitude']),
        xytext=(10, 10),
        textcoords='offset points',
        fontsize=10,
        color='black',
        weight='bold',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='white', alpha=0.85, edgecolor='gray'),
        zorder=11
    )

plt.colorbar(im, ax=ax, label='Particle Density', fraction=0.046, pad=0.04)
ax.set_xlabel('Longitude (°E)', fontsize=13)
ax.set_ylabel('Latitude (°N)', fontsize=13)
ax.set_title(
    'Particle Density Distribution\n2022-06-01 to 2022-07-11',
    fontsize=15,
    weight='bold'
)
ax.legend(fontsize=11, loc='upper left', framealpha=0.9, edgecolor='gray')
ax.grid(True, alpha=0.3)
ax.set_xlim(bounds[0], bounds[2])
ax.set_ylim(bounds[1], bounds[3])

# 保存PNG和SVG
density_file_png = f'{OUTPUT_DIR}/particle_density_with_basemap.png'
density_file_svg = f'{OUTPUT_DIR}/particle_density_with_basemap.svg'
plt.savefig(density_file_png, dpi=300, bbox_inches='tight')
plt.savefig(density_file_svg, format='svg', bbox_inches='tight')
print(f"[OK] 密度图已保存: {density_file_png}")
print(f"[OK] 密度图已保存: {density_file_svg}")
plt.close()

# ==================== 重新生成轨迹图 ====================
print("\n生成轨迹图...")

fig, ax = plt.subplots(figsize=(16, 14))

# 裁剪并绘制底图
if gdf is not None:
    # 裁剪底图到绘图范围
    gdf_clipped = gdf.cx[bounds[0]:bounds[2], bounds[1]:bounds[3]]
    gdf_clipped.plot(ax=ax, color='lightgray', edgecolor='black', linewidth=0.8, alpha=0.6, zorder=1)

# 绘制轨迹 - 按排放源分组着色，使用平滑曲线
source_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
n_plot_per_source = 20  # 每个排放源采样20条轨迹

plotted_sources = set()  # 记录已绘制图例的排放源

for source_idx in range(len(sources)):
    # 找到该排放源的粒子
    source_particles = np.where(source_ids == source_idx)[0]

    # 随机采样
    n_sample = min(n_plot_per_source, len(source_particles))
    sampled = np.random.choice(source_particles, n_sample, replace=False)

    for particle_idx in sampled:
        traj = trajectory[:, particle_idx, :]
        valid = ~(np.isnan(traj[:, 0]) | np.isnan(traj[:, 1]))

        if np.sum(valid) < 3:  # 至少需要3个点才能插值
            continue

        traj_valid = traj[valid]

        # 限制在底图范围内
        in_range = ((traj_valid[:, 0] >= bounds[0]) & (traj_valid[:, 0] <= bounds[2]) &
                    (traj_valid[:, 1] >= bounds[1]) & (traj_valid[:, 1] <= bounds[3]))

        if np.sum(in_range) < 3:
            continue

        # 平滑处理：使用样条插值
        try:
            t = np.arange(len(traj_valid))
            # 三次样条插值
            t_smooth = np.linspace(0, len(traj_valid) - 1, len(traj_valid) * 3)
            spl_lon = make_interp_spline(t, traj_valid[:, 0], k=min(3, len(t)-1))
            spl_lat = make_interp_spline(t, traj_valid[:, 1], k=min(3, len(t)-1))
            lon_smooth = spl_lon(t_smooth)
            lat_smooth = spl_lat(t_smooth)

            # 绘制平滑曲线
            label = sources.iloc[source_idx]['Point'] if source_idx not in plotted_sources else None
            ax.plot(lon_smooth, lat_smooth,
                   color=source_colors[source_idx % len(source_colors)],
                   alpha=0.5, linewidth=1.8, label=label, zorder=2)
            plotted_sources.add(source_idx)
        except:
            # 如果插值失败，使用原始轨迹
            label = sources.iloc[source_idx]['Point'] if source_idx not in plotted_sources else None
            ax.plot(traj_valid[:, 0], traj_valid[:, 1],
                   color=source_colors[source_idx % len(source_colors)],
                   alpha=0.5, linewidth=1.8, label=label, zorder=2)
            plotted_sources.add(source_idx)

# 标记排放口 - 使用不同颜色的圆点
for idx, source in sources.iterrows():
    ax.scatter(
        source['longitude'],
        source['latitude'],
        c=source_colors[idx % len(source_colors)],
        s=200,
        marker='o',
        edgecolors='white',
        linewidths=2.5,
        zorder=10
    )
    ax.annotate(
        source['Point'],
        (source['longitude'], source['latitude']),
        xytext=(10, 10),
        textcoords='offset points',
        fontsize=10,
        color='black',
        weight='bold',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='white', alpha=0.85, edgecolor='gray'),
        zorder=11
    )

ax.set_xlabel('Longitude (°E)', fontsize=13)
ax.set_ylabel('Latitude (°N)', fontsize=13)
ax.set_title(
    f'Particle Trajectories (Sample: {n_plot_per_source} per source)\n2022-06-01 to 2022-07-11',
    fontsize=15,
    weight='bold'
)
ax.legend(fontsize=11, loc='upper left', framealpha=0.9, edgecolor='gray')
ax.grid(True, alpha=0.3)
ax.set_xlim(bounds[0], bounds[2])
ax.set_ylim(bounds[1], bounds[3])

# 保存PNG和SVG
traj_file_png = f'{OUTPUT_DIR}/particle_trajectories_with_basemap.png'
traj_file_svg = f'{OUTPUT_DIR}/particle_trajectories_with_basemap.svg'
plt.savefig(traj_file_png, dpi=300, bbox_inches='tight')
plt.savefig(traj_file_svg, format='svg', bbox_inches='tight')
print(f"[OK] 轨迹图已保存: {traj_file_png}")
print(f"[OK] 轨迹图已保存: {traj_file_svg}")
plt.close()

print("\n" + "=" * 60)
print("完成！")
print("=" * 60)
print(f"结果保存在: {OUTPUT_DIR}")
print(f"- 密度图PNG: particle_density_with_basemap.png")
print(f"- 密度图SVG: particle_density_with_basemap.svg")
print(f"- 轨迹图PNG: particle_trajectories_with_basemap.png")
print(f"- 轨迹图SVG: particle_trajectories_with_basemap.svg")
print("=" * 60)
