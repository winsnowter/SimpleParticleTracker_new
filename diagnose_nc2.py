"""
诊断文件2的问题
"""
import netCDF4 as nc
import numpy as np
from datetime import datetime, timedelta

nc_file2 = r'E:\HK_model\202206_runtime\202206_June_run_July.dsproj_data\HK-DFM\output\HK-DFM_map.nc'
BASE_DATE = datetime(2022, 1, 1)

print("=" * 70)
print("诊断文件2")
print("=" * 70)

try:
    ds = nc.Dataset(nc_file2, 'r')

    # 读取时间
    times = ds.variables['time'][:]
    n_times = len(times)

    print(f"\n时间步数: {n_times}")
    print(f"\n前10个时间点:")
    for i in range(min(10, n_times)):
        t = BASE_DATE + timedelta(seconds=float(times[i]))
        print(f"  [{i}] {times[i]:12.1f} 秒 -> {t}")

    print(f"\n后10个时间点:")
    for i in range(max(0, n_times-10), n_times):
        t = BASE_DATE + timedelta(seconds=float(times[i]))
        print(f"  [{i}] {times[i]:12.1f} 秒 -> {t}")

    # 检查时间是否单调递增
    time_diffs = np.diff(times)
    print(f"\n时间间隔统计:")
    print(f"  平均间隔: {time_diffs.mean():.1f} 秒")
    print(f"  最小间隔: {time_diffs.min():.1f} 秒")
    print(f"  最大间隔: {time_diffs.max():.1f} 秒")

    # 检查是否有负值（时间倒退）
    negative_diffs = time_diffs < 0
    if np.any(negative_diffs):
        print(f"\n[WARNING] 发现时间倒退！")
        indices = np.where(negative_diffs)[0]
        for idx in indices[:5]:  # 只显示前5个
            t1 = BASE_DATE + timedelta(seconds=float(times[idx]))
            t2 = BASE_DATE + timedelta(seconds=float(times[idx+1]))
            print(f"  位置 {idx}: {t1} -> {t2} (倒退 {-time_diffs[idx]:.1f} 秒)")
    else:
        print(f"\n[OK] 时间单调递增")

    # 检查关键变量
    print(f"\n关键变量检查:")
    if 'mesh2d_ucx' in ds.variables:
        ucx = ds.variables['mesh2d_ucx']
        print(f"  mesh2d_ucx: shape = {ucx.shape}, dtype = {ucx.dtype}")
        print(f"    第一个时间步有效数据: {(~ucx[0].mask).sum() if hasattr(ucx[0], 'mask') else 'N/A'}")

    if 'mesh2d_ucy' in ds.variables:
        ucy = ds.variables['mesh2d_ucy']
        print(f"  mesh2d_ucy: shape = {ucy.shape}, dtype = {ucy.dtype}")

    ds.close()
    print(f"\n[OK] 文件可以正常读取")

except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()

print("=" * 70)
