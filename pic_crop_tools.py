import argparse
from pathlib import Path

import cv2
import numpy as np


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def normalize_stem(stem: str) -> str:
	return stem.strip().casefold()


def imread_unicode(path: Path, flags: int = cv2.IMREAD_UNCHANGED):
	data = np.fromfile(str(path), dtype=np.uint8)
	if data.size == 0:
		return None
	return cv2.imdecode(data, flags)


def imwrite_unicode(path: Path, image) -> bool:
	ext = path.suffix if path.suffix else ".png"
	ok, encoded = cv2.imencode(ext, image)
	if not ok:
		return False
	encoded.tofile(str(path))
	return True


def collect_images(image_dir: Path):
	return sorted(
		[p for p in image_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS],
		key=lambda p: p.name.lower(),
	)


def collect_gt_by_stem(gt_dir: Path):
	gt_map = {}
	gt_files = sorted(
		[p for p in gt_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS],
		key=lambda p: p.name.lower(),
	)
	for gt_path in gt_files:
		stem = normalize_stem(gt_path.stem)
		if stem not in gt_map:
			gt_map[stem] = gt_path
		else:
			print(f"[提示] GT存在同名主干重复，保留首个: {stem} -> {gt_map[stem].name}")
	return gt_map


def crop_pair(image_path: Path, gt_path: Path, out_image_dir: Path, out_gt_dir: Path):
	image = imread_unicode(image_path, cv2.IMREAD_COLOR)
	gt = imread_unicode(gt_path, cv2.IMREAD_UNCHANGED)

	if image is None:
		print(f"[跳过] 原图读取失败: {image_path}")
		return
	if gt is None:
		print(f"[跳过] GT 读取失败: {gt_path}")
		return
	if image.shape[:2] != gt.shape[:2]:
		print(
			f"[跳过] 尺寸不一致: {image_path.name} | image={image.shape[:2]} gt={gt.shape[:2]}"
		)
		return

	tip = (
		f"{image_path.name} | 拖拽框选ROI, Enter/Space确认, c取消"
	)
	print(tip)
	x, y, w, h = cv2.selectROI("Crop ROI", image, showCrosshair=True, fromCenter=False)
	cv2.destroyWindow("Crop ROI")

	if w <= 0 or h <= 0:
		print(f"[跳过] 未选择有效ROI: {image_path.name}")
		return

	x2 = x + w
	y2 = y + h
	crop_image = image[y:y2, x:x2]
	crop_gt = gt[y:y2, x:x2]

	image_out_path = out_image_dir / image_path.name
	gt_out_path = out_gt_dir / gt_path.name

	ok_img = imwrite_unicode(image_out_path, crop_image)
	ok_gt = imwrite_unicode(gt_out_path, crop_gt)

	if ok_img and ok_gt:
		print(f"[完成] 已保存: {image_out_path} | {gt_out_path}")
	else:
		print(f"[失败] 保存失败: {image_path.name}")


def main():
	parser = argparse.ArgumentParser(description="交互式同步裁剪 image 与 groundtruth")
	parser.add_argument("--image-dir", required=True, help="原图目录")
	parser.add_argument("--gt-dir", required=True, help="groundtruth目录")
	parser.add_argument("--output-root", default="crop", help="输出根目录，默认 crop")
	args = parser.parse_args()

	image_dir = Path(args.image_dir)
	gt_dir = Path(args.gt_dir)
	output_root = Path(args.output_root)

	if not image_dir.exists() or not image_dir.is_dir():
		raise FileNotFoundError(f"原图目录不存在: {image_dir}")
	if not gt_dir.exists() or not gt_dir.is_dir():
		raise FileNotFoundError(f"GT 目录不存在: {gt_dir}")

	out_image_dir = output_root / "image"
	out_gt_dir = output_root / "gt"
	out_image_dir.mkdir(parents=True, exist_ok=True)
	out_gt_dir.mkdir(parents=True, exist_ok=True)

	image_files = collect_images(image_dir)
	gt_by_stem = collect_gt_by_stem(gt_dir)
	if not image_files:
		print("未找到可处理图片。")
		return

	print(f"待处理图片数量: {len(image_files)}")

	missing_gt = 0
	processed = 0
	for image_path in image_files:
		gt_path = gt_by_stem.get(normalize_stem(image_path.stem))
		if gt_path is None:
			print(f"[跳过] 未找到同名主干GT: {image_path.stem}")
			missing_gt += 1
			continue

		crop_pair(image_path, gt_path, out_image_dir, out_gt_dir)
		processed += 1

	cv2.destroyAllWindows()
	print(f"处理结束。尝试处理: {processed}，缺失GT: {missing_gt}")


if __name__ == "__main__":
	main()
