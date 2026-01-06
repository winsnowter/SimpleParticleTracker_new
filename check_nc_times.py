"""
检查两个NC文件的时间范围
"""
import netCDF4 as nc
from datetime import datetime, timedelta

print("=" * 70)
print("检查NC文件时间范围")
print("=" * 70)

# 文件路径
nc_file1 = r'E:\HK_model\202206_runtime\202206_June_run.dsproj_data\HK-DFM\output\HK-DFM_map.nc'
nc_file2 = r'E:\HK_model\202206_runtime\202206_June_run_July.dsproj_data\HK-DFM\output\HK-DFM_map.nc'

BASE_DATE = datetime(2022, 1, 1)

def check_nc_file(nc_path, label):
    print(f"\n{label}:")
    print(f"文件: {nc_path}")

    ds = nc.Dataset(nc_path, 'r')

    # 读取时间
    times = ds.variables['time'][:]
    n_times = len(times)

    # 转换为日期
    start_time = BASE_DATE + timedelta(seconds=float(times[0]))
    end_time = BASE_DATE + timedelta(seconds=float(times[-1]))

    print(f"时间步数: {n_times}")
    print(f"时间范围: {start_time} 至 {end_time}")
    print(f"时间间隔: {times[1] - times[0]} 秒")
    print(f"总天数: {(times[-1] - times[0]) / 86400:.1f} 天")

    # 检查其他维度
    print(f"\n维度信息:")
    for dim_name, dim in ds.dimensions.items():
        print(f"  {dim_name}: {len(dim)}")

    # 检查关键变量
    print(f"\n关键变量:")
    if 'mesh2d_ucx' in ds.variables:
        ucx = ds.variables['mesh2d_ucx']
        print(f"  mesh2d_ucx: shape = {ucx.shape}")
    if 'mesh2d_ucy' in ds.variables:
        ucy = ds.variables['mesh2d_ucy']
        print(f"  mesh2d_ucy: shape = {ucy.shape}")

    ds.close()

    return times[0], times[-1], n_times

# 检查两个文件
print("\n" + "=" * 70)
start1, end1, n1 = check_nc_file(nc_file1, "文件1 (6.1-7.11)")

print("\n" + "=" * 70)
start2, end2, n2 = check_nc_file(nc_file2, "文件2 (7.11-8.11)")

# 检查时间衔接
print("\n" + "=" * 70)
print("时间衔接检查:")
print("=" * 70)

time1_end = BASE_DATE + timedelta(seconds=float(end1))
time2_start = BASE_DATE + timedelta(seconds=float(start2))

print(f"文件1结束时间: {time1_end}")
print(f"文件2开始时间: {time2_start}")

if time1_end == time2_start:
    print("✓ 时间完全衔接，有重叠时间点需要去重")
elif abs((time2_start - time1_end).total_seconds()) < 3600:
    print("✓ 时间基本衔接")
else:
    print(f"⚠ 警告：时间间隔 {(time2_start - time1_end).total_seconds()/3600:.1f} 小时")

print(f"\n合并后预计时间步数: {n1 + n2 - 1} (去除重复时间点)")
print("=" * 70)
