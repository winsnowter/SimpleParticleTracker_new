"""
合并两个Delft3D FM NetCDF文件
将 6.1-7.16 和 7.11-8.11 合并为 6.1-8.11
"""
import netCDF4 as nc
import numpy as np
from datetime import datetime, timedelta
import os

print("=" * 70)
print("合并 Delft3D FM NetCDF 文件")
print("=" * 70)

# 文件路径
nc_file1 = r'E:\HK_model\202206_runtime\202206_June_run.dsproj_data\HK-DFM\output\HK-DFM_map.nc'
nc_file2 = r'E:\HK_model\202206_runtime\202206_June_run_July.dsproj_data\HK-DFM\output\HK-DFM_map.nc'
output_file = r'D:\1\HK-DFM_map_merged_20220601_20220801.nc'  # 改为8月1日

BASE_DATE = datetime(2022, 1, 1)

# 文件2的有效时间步范围（跳过损坏的数据）
FILE2_VALID_END = 1041  # 只使用前1041步（7.11-8.01），后面全是0

print(f"\n输入文件1: {nc_file1}")
print(f"输入文件2: {nc_file2}")
print(f"输出文件: {output_file}")

# 打开两个文件
print("\n[1/5] 打开NC文件...")
try:
    ds1 = nc.Dataset(nc_file1, 'r')
    print(f"[OK] 文件1已打开")
except Exception as e:
    print(f"[ERROR] 无法打开文件1: {e}")
    exit(1)

try:
    ds2 = nc.Dataset(nc_file2, 'r')
    print(f"[OK] 文件2已打开")
except Exception as e:
    print(f"[ERROR] 无法打开文件2: {e}")
    print(f"\n提示：请确保文件未被Delft3D或其他程序占用")
    ds1.close()
    exit(1)

# 读取时间信息
times1 = ds1.variables['time'][:]
times2_full = ds2.variables['time'][:]

# 只使用文件2的有效部分
times2 = times2_full[:FILE2_VALID_END]

n_times1 = len(times1)
n_times2 = len(times2)
n_times2_full = len(times2_full)

start_time1 = BASE_DATE + timedelta(seconds=float(times1[0]))
end_time1 = BASE_DATE + timedelta(seconds=float(times1[-1]))
start_time2 = BASE_DATE + timedelta(seconds=float(times2[0]))
end_time2 = BASE_DATE + timedelta(seconds=float(times2[-1]))

print(f"\n[2/5] 检查时间信息...")
print(f"文件1: {start_time1} 至 {end_time1} ({n_times1} 步)")
print(f"文件2（原始）: {n_times2_full} 步")
print(f"文件2（有效）: {start_time2} 至 {end_time2} ({n_times2} 步，跳过后{n_times2_full-n_times2}步损坏数据)")

# 找到重叠时间点
overlap_idx = np.where(times2[0] == times1)[0]
if len(overlap_idx) > 0:
    print(f"\n[OK] 找到重叠时间点在文件1的索引: {overlap_idx[0]}")
    print(f"  重叠时间: {BASE_DATE + timedelta(seconds=float(times1[overlap_idx[0]]))}")
    # 文件1取到重叠点（包含），文件2从重叠点后开始（不包含）
    idx1_end = overlap_idx[0] + 1
    idx2_start = 1
else:
    print(f"\n[WARNING] 未找到精确重叠点，使用文件1全部数据")
    idx1_end = n_times1
    idx2_start = 0

# 合并后的时间
times_merged = np.concatenate([times1[:idx1_end], times2[idx2_start:]])
n_times_merged = len(times_merged)

start_merged = BASE_DATE + timedelta(seconds=float(times_merged[0]))
end_merged = BASE_DATE + timedelta(seconds=float(times_merged[-1]))

print(f"\n合并后: {start_merged} 至 {end_merged} ({n_times_merged} 步)")
print(f"  文件1贡献: {idx1_end} 步")
print(f"  文件2贡献: {n_times2 - idx2_start} 步")

# 创建输出文件
print(f"\n[3/5] 创建输出文件...")
print(f"  路径: {output_file}")

# 检查输出文件是否已存在
if os.path.exists(output_file):
    print(f"  [WARNING] 文件已存在，将覆盖！")
    os.remove(output_file)

ds_out = nc.Dataset(output_file, 'w', format='NETCDF4')

# 复制维度
print(f"\n[4/5] 复制维度...")
for dim_name, dim in ds1.dimensions.items():
    if dim_name == 'time':
        ds_out.createDimension(dim_name, n_times_merged)
        print(f"  {dim_name}: {n_times_merged} (合并后)")
    else:
        ds_out.createDimension(dim_name, len(dim) if not dim.isunlimited() else None)
        print(f"  {dim_name}: {len(dim)}")

# 复制全局属性
for attr_name in ds1.ncattrs():
    ds_out.setncattr(attr_name, ds1.getncattr(attr_name))

print(f"\n[5/5] 复制变量...")

# 需要沿时间维度合并的变量列表（3D/4D变量）
time_dependent_3d_vars = ['mesh2d_ucx', 'mesh2d_ucy', 'mesh2d_s1', 'mesh2d_waterdepth', 'mesh2d_sa1', 'mesh2d_tem1']

# 1D时间变量需要重新生成而不是合并
time_1d_vars = ['time', 'timestep']

total_vars = len(ds1.variables)
processed = 0

for var_name, var in ds1.variables.items():
    processed += 1

    # 创建变量
    var_out = ds_out.createVariable(var_name, var.datatype, var.dimensions,
                                      zlib=True, complevel=4)

    # 复制属性
    for attr_name in var.ncattrs():
        if attr_name != '_FillValue':
            var_out.setncattr(attr_name, var.getncattr(attr_name))

    # 复制数据
    if 'time' in var.dimensions:
        # 所有包含时间维度的变量
        time_axis = var.dimensions.index('time')

        if var_name in time_1d_vars:
            # 1D时间变量特殊处理
            print(f"  [{processed}/{total_vars}] {var_name} (1D时间变量)")

            if var_name == 'time':
                var_out[:] = times_merged
            elif var_name == 'timestep':
                # timestep 是时间步序号，重新生成
                var_out[:] = np.arange(n_times_merged)
        else:
            # 所有其他时间相关变量（2D/3D/4D）沿时间维度合并
            print(f"  [{processed}/{total_vars}] {var_name} (时间相关, shape={var.shape}) - 合并中...")

            if time_axis == 0:
                # 时间是第一个维度，直接沿第一维合并
                var_out[:idx1_end] = var[:idx1_end]
                if var_name in ds2.variables:
                    # 只读取文件2的有效部分
                    var2_data = ds2.variables[var_name][idx2_start:FILE2_VALID_END]
                    var_out[idx1_end:] = var2_data
                else:
                    print(f"    [WARNING] 文件2中没有{var_name}，只复制文件1数据")
            else:
                print(f"    [WARNING] 时间不是第一个维度(axis={time_axis})，只复制文件1数据")
                var_out[:] = var[:]
    else:
        # 时间无关变量，直接复制
        print(f"  [{processed}/{total_vars}] {var_name} (静态数据, shape={var.shape})")
        var_out[:] = var[:]

# 关闭文件
ds1.close()
ds2.close()
ds_out.close()

print("\n" + "=" * 70)
print("[OK] 合并完成！")
print("=" * 70)
print(f"输出文件: {output_file}")
print(f"时间范围: {start_merged} 至 {end_merged}")
print(f"时间步数: {n_times_merged}")
print(f"文件大小: {os.path.getsize(output_file) / (1024**3):.2f} GB")
print("=" * 70)

print("\n提示：现在可以使用此文件进行粒子追踪了")
print(f"修改 optimized_tracking.py 中的 MAP_FILE 路径为:")
print(f"  {output_file}")
