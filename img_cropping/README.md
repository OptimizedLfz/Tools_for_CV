# pic_crop_tools

一个用于**交互式同步裁剪**的数据准备工具：

- 遍历原始图像目录中的图片；
- 为每张图弹出可自由框选的裁剪窗口；
- 按同名文件找到对应 groundtruth（GT）；
- 将 image 与 GT 按**同一位置、同一尺寸**裁剪；
- 分别保存到 `crop/image` 和 `crop/gt`（可自定义输出根目录）。

---

## 1. 环境要求

- Python 3.8+
- `opencv-python`
- `numpy`

安装依赖：

```bash
pip install opencv-python numpy
```

---

## 2. 文件结构示例

```text
your_project/
├─ images/                # 原始图像目录
│  ├─ 0001.png
│  └─ 0002.png
├─ gt/                    # 对应GT目录（文件名需与images一致）
│  ├─ 0001.png
│  └─ 0002.png
└─ pic_crop_tools.py
```

---

## 3. 使用方法

在 `pic_crop_tools.py` 所在目录执行：

```bash
python pic_crop_tools.py --image-dir "E:/your/images" --gt-dir "E:/your/gt"
```

自定义输出目录：

```bash
python pic_crop_tools.py --image-dir "E:/your/images" --gt-dir "E:/your/gt" --output-root "E:/your/crop"
```

参数说明：

- `--image-dir`：原图目录（必填）
- `--gt-dir`：GT 目录（必填）
- `--output-root`：输出根目录（可选，默认 `crop`）

---

## 4. 裁剪窗口操作说明

每张图会弹出 OpenCV ROI 选择窗口：

- 鼠标拖拽：框选裁剪区域
- `Enter` 或 `Space`：确认裁剪
- `c`：取消当前图片的裁剪（跳过该图片）

---

## 5. 输出结果

默认会生成：

```text
crop/
├─ image/
│  ├─ 0001.png
│  └─ 0002.png
└─ gt/
   ├─ 0001.png
   └─ 0002.png
```

其中同名 `image` 与 `gt` 已按相同 ROI 同步裁剪。

---

## 6. 注意事项

- 仅处理常见图片格式：`.jpg .jpeg .png .bmp .tif .tiff .webp`
- GT 按**同名主干**匹配（如 `001.jpg` 可匹配 `001.png`），未匹配会跳过并提示
- 原图与 GT 的宽高必须一致，否则会跳过并提示
- 包含中文路径/文件名的情况已做兼容读取与保存处理
