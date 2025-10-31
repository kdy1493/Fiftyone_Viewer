"""
FiftyOne 데이터셋 뷰어 스크립트 (설정 파일 기반)
=====================================================

이 스크립트는 YAML 설정 파일에 정의된 정보를 바탕으로
COCO 또는 YOLO 형식의 객체 탐지 데이터셋을 FiftyOne으로 로드하여 시각화합니다.

[사용 방법]

1. `configs/fiftyone_viewer.yaml` 파일을 열어 시각화할 데이터셋 정보를 수정합니다.

2. 아래 명령어를 실행합니다.
   python scripts/fiftyone_viewer.py --config configs/fiftyone_viewer.yaml

[설정 파일 인자 설명]
format: 데이터셋 형식 ('coco' 또는 'yolo').
dataset_name: FiftyOne에 표시될 데이터셋의 이름.

# --- COCO 전용 ---
image_path: 이미지 파일이 있는 디렉토리 경로.
labels_path: 라벨 파일 경로 (COCO의 경우 .json 파일).

# --- YOLO 전용 ---
dataset_dir: YOLO 데이터셋 루트 폴더 경로 (train, val 폴더 등을 포함).
split: 로드할 데이터 분할 ('train', 'val', 'test').
classes: 클래스 이름의 리스트 (설정 파일에 직접 정의).
"""
import fiftyone as fo
from fiftyone.utils.yolo import YOLOv5DatasetImporter
import argparse
import os
import yaml
from types import SimpleNamespace
import tempfile
import atexit
import pathlib

# 실행 종료 시 임시 파일을 자동으로 정리하기 위한 설정
_TEMP_FILES = []

def _cleanup_temp_files():
    for path in _TEMP_FILES:
        try:
            if os.path.exists(path):
                os.remove(path)
                print(f"Cleaned up temporary file: {path}")
        except OSError as e:
            print(f"Error removing temporary file {path}: {e}")

atexit.register(_cleanup_temp_files)

def generate_temp_yolo_yaml(config):
    """
    fiftyone_viewer.yaml의 정보를 바탕으로 임시 dataset.yaml 파일을 생성합니다.
    """
    try:
        # 모든 경로를 절대 경로 + POSIX 형식으로 변환하여 모호함을 제거합니다.
        # 'path' 키는 fiftyone 임포터가 오해할 수 있으므로 사용하지 않습니다.
        root_path = pathlib.Path(config.dataset_dir).resolve()
        yolo_config_dict = {
            'train': root_path.joinpath('train', 'images').as_posix(),
            'val': root_path.joinpath('val', 'images').as_posix(),
            'test': root_path.joinpath('test', 'images').as_posix(),
            'names': config.classes,
        }
        
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".yaml", encoding='utf-8') as f:
            yaml.dump(yolo_config_dict, f, default_flow_style=False)
            temp_yaml_path = f.name

        _TEMP_FILES.append(temp_yaml_path)
        print(f"Generated temporary YOLO config: {temp_yaml_path}")
        return temp_yaml_path

    except Exception as e:
        print(f"Error creating temporary dataset.yaml file: {e}")
        return None

def load_dataset(config):
    """
    제공된 설정을 기반으로 FiftyOne 데이터셋을 로드합니다.
    """
    
    # 데이터셋이 이미 존재하면 삭제하여 새로 로드합니다.
    if fo.dataset_exists(config.dataset_name):
        fo.delete_dataset(config.dataset_name)
        print(f"Deleted existing dataset: '{config.dataset_name}'")

    print(f"Loading dataset '{config.dataset_name}' from format '{config.format}'...")
    
    dataset = None
    try:
        if config.format == 'coco':
            dataset = fo.Dataset.from_dir(
                dataset_type=fo.types.COCODetectionDataset,
                name=config.dataset_name,
                data_path=config.image_path,
                labels_path=config.labels_path,
            )
        
        elif config.format == 'yolo':
            if not (hasattr(config, 'dataset_dir') and hasattr(config, 'classes') and hasattr(config, 'split')):
                raise ValueError("YOLO format requires 'dataset_dir', 'classes', and 'split' in the config file.")
            
            temp_yaml_path = generate_temp_yolo_yaml(config)
            if not temp_yaml_path:
                return None

            # from_dir 대신, 저수준 Importer를 직접 사용하여 안정성을 확보합니다.
            importer = YOLOv5DatasetImporter(
                yaml_path=temp_yaml_path,
                split=config.split
            )
            
            dataset = fo.Dataset(config.dataset_name)
            dataset.merge_importer(importer)

        else:
            print(f"Error: Unsupported format '{config.format}'.")
            return None

    except Exception as e:
        print(f"\n--- 데이터 로드 중 오류 발생 ---")
        print(e)
        print("----------------------------------\n")
        print("경로와 형식이 올바른지 확인하세요.")
        if config.format == 'coco':
            print("> COCO 형식은 다음을 예상합니다:")
            print(f"  image_path: {config.image_path} (이미지 폴더)")
            print(f"  labels_path: {config.labels_path} (annotations.json 파일)")
        elif config.format == 'yolo':
            print("> YOLO 형식은 다음을 예상합니다:")
            print(f"  dataset_dir: {getattr(config, 'dataset_dir', '경로/입력')} (데이터셋 루트 폴더)")
            print(f"  split: {getattr(config, 'split', 'train')} ('train', 'val', 또는 'test')")
            print(f"  classes: {getattr(config, 'classes', '리스트')} (YAML에 정의된 리스트)")
        return None

    if dataset:
        dataset.persistent = True
        print(f"\nSuccessfully loaded {len(dataset)} samples.")
        print(f"Dataset '{config.dataset_name}' is ready.")
        
    return dataset

def main():
    parser = argparse.ArgumentParser(description="Load Object Detection datasets into FiftyOne Viewer using a config file.")
    
    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to the YAML configuration file."
    )

    args = parser.parse_args()

    # Load config from YAML file
    try:
        with open(args.config, 'r', encoding='utf-8') as f:
            config_dict = yaml.safe_load(f)
        # Convert dict to namespace object for dot notation access (e.g., config.format)
        config = SimpleNamespace(**config_dict)
    except FileNotFoundError:
        print(f"Error: Config file not found at '{args.config}'")
        return
    except Exception as e:
        print(f"Error parsing YAML file: {e}")
        return
    
    dataset = load_dataset(config)
    
    if dataset:
        # FiftyOne 앱 실행
        print("Launching FiftyOne App...")
        session = fo.launch_app(dataset)

        if session:
            print("FiftyOne App is running. The session will be kept alive.")
            print("Press Ctrl+C in this terminal to exit.")
            session.wait()
            print("Session ended.")
        else:
            print("Failed to launch FiftyOne App session.")

if __name__ == "__main__":
    main()