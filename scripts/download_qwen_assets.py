from __future__ import annotations

import argparse
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]


def resolve_path(value: str) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = BASE_DIR / path
    return path.resolve()


def download_from_huggingface(repo_id: str, target_dir: Path, revision: str | None) -> None:
    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise RuntimeError(
            "缺少 huggingface_hub，请先执行 `pip install -r requirements.txt`。"
        ) from exc

    snapshot_download(
        repo_id=repo_id,
        local_dir=str(target_dir),
        revision=revision,
        local_dir_use_symlinks=False,
        resume_download=True,
    )


def download_from_modelscope(repo_id: str, target_dir: Path, revision: str | None) -> None:
    try:
        from modelscope import snapshot_download
    except ImportError as exc:
        raise RuntimeError(
            "若要使用 ModelScope 下载，请先安装 `pip install modelscope`。"
        ) from exc

    snapshot_download(
        model_id=repo_id,
        cache_dir=str(target_dir.parent),
        local_dir=str(target_dir),
        revision=revision,
    )


def download_repo(source: str, repo_id: str, target_dir: Path, revision: str | None) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"开始下载 {repo_id} -> {target_dir}")

    if source == "huggingface":
        download_from_huggingface(repo_id, target_dir, revision)
    elif source == "modelscope":
        download_from_modelscope(repo_id, target_dir, revision)
    else:
        raise ValueError(f"不支持的下载源: {source}")

    print(f"下载完成: {target_dir}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="下载 Qwen Image 模型和可选 LoRA 到本地目录")
    parser.add_argument(
        "--source",
        choices=["huggingface", "modelscope"],
        default="huggingface",
        help="模型下载源",
    )
    parser.add_argument(
        "--revision",
        default=None,
        help="可选 revision/tag/commit",
    )
    parser.add_argument(
        "--model-id",
        default="Qwen/Qwen-Image",
        help="基础模型仓库 ID",
    )
    parser.add_argument(
        "--model-dir",
        default="storage/models/Qwen-Image",
        help="基础模型保存目录",
    )
    parser.add_argument(
        "--lora-id",
        default=None,
        help="可选 LoRA 仓库 ID",
    )
    parser.add_argument(
        "--lora-dir",
        default="storage/loras/interior-panorama-lora",
        help="LoRA 保存目录",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    model_dir = resolve_path(args.model_dir)
    download_repo(args.source, args.model_id, model_dir, args.revision)

    if args.lora_id:
        lora_dir = resolve_path(args.lora_dir)
        download_repo(args.source, args.lora_id, lora_dir, args.revision)
    else:
        print("未指定 --lora-id，本次仅下载基础模型。")


if __name__ == "__main__":
    main()
