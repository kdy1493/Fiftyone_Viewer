# FiftyOne Viewer

## 개요

이 프로젝트는 COCO 또는 YOLO 형식의 객체 탐지 데이터셋을 FiftyOne으로 간편하게 시각화하기 위한 스크립트와 설정 파일을 제공합니다. 단일 YAML 설정 파일(`configs/fiftyone_viewer.yaml`)을 수정하는 것만으로 다양한 데이터셋을 손쉽게 불러오고 확인할 수 있습니다.

## 주요 기능

- **다중 포맷 지원**: COCO와 YOLO 데이터셋 형식을 모두 지원합니다.
- **간편한 설정**: `configs/fiftyone_viewer.yaml` 파일 하나로 시각화할 데이터셋을 손쉽게 변경할 수 있습니다.
- **자동 데이터셋 관리**: 스크립트를 재실행하면 기존에 로드된 동일 이름의 데이터셋을 자동으로 삭제하고 새로 불러옵니다.
- **안정적인 로딩**: FiftyOne의 강력한 내장 임포터를 활용하여 안정적으로 데이터를 로드합니다.

## 요구 사항

- Python 3.11 이상

## 설치 방법

`uv`는 Rust로 작성된 매우 빠른 Python 패키지 관리 도구입니다. 이 프로젝트는 `uv`를 사용하여 환경을 설정하는 것을 권장합니다.

1.  **가상 환경 생성 및 의존성 설치**

    ```powershell
    # 가상 환경 생성
    uv venv

    # 의존성 설치 (pyproject.toml 기반)
    uv sync
    ```

2.  **가상 환경 활성화**

    ```powershell
    # 가상 환경 활성화 (Windows)
    .\.venv\Scripts\activate
    ```

## 사용 방법

### 빠른 시작: `coco_lp` 예제 실행하기

이 저장소에는 `data/coco_lp`라는 예제 COCO 데이터셋이 포함되어 있습니다. 아래 단계를 따라 이 예제 데이터셋을 바로 시각화해볼 수 있습니다.

1.  **`configs/fiftyone_viewer.yaml` 파일 수정**

    파일을 열어 아래 `coco` 형식 예제의 주석을 해제합니다. `coco_lp` 데이터셋에 맞게 경로가 이미 설정되어 있습니다.

    ```yaml
    # --- Example: COCO Dataset ---
    # -----------------------------
    format: "coco"
    dataset_name: "coco_lp_example"
    image_path: "data/coco_lp/train"
    labels_path: "data/coco_lp/train/custom_train.json"
    ```

2.  **스크립트 실행**

    ```powershell
    python scripts/fiftyone_viewer.py --config configs/fiftyone_viewer.yaml
    ```
    
    잠시 후 FiftyOne 뷰어가 실행되며 `coco_lp` 데이터셋의 이미지와 바운딩 박스를 확인할 수 있습니다.

### 일반 사용법

1.  **설정 파일 수정**

    `configs/fiftyone_viewer.yaml` 파일을 열고, 불러오고 싶은 데이터셋 형식에 맞는 예제의 주석을 해제한 뒤 자신의 데이터셋 정보에 맞게 경로, 이름 등을 수정합니다.

    **YOLO 형식 예시:**
    ```yaml
    format: "yolo"
    dataset_name: "my-yolo-dataset"
    dataset_dir: "data/my_yolo_dataset"
    split: "train" # 또는 "val", "test"
    classes:
      - class1
      - class2
    ```

    **COCO 형식 예시:**
    ```yaml
    format: "coco"
    dataset_name: "my-coco-dataset"
    image_path: "data/my_coco_dataset/images"
    labels_path: "data/my_coco_dataset/annotations.json"
    ```

2.  **스크립트 실행**

    아래 명령어를 실행하여 FiftyOne 뷰어를 실행합니다.

    ```powershell
    python scripts/fiftyone_viewer.py --config configs/fiftyone_viewer.yaml
    ```

## 설정 파일 상세 설명

- `format`: 불러올 데이터셋의 형식. `"coco"` 또는 `"yolo"`를 지정합니다.
- `dataset_name`: FiftyOne에 표시될 데이터셋의 고유한 이름.

### COCO 전용 인자

- `image_path`: 이미지 파일들이 들어있는 폴더의 경로.
- `labels_path`: COCO 형식의 `.json` 어노테이션 파일 경로.

### YOLO 전용 인자

- `dataset_dir`: 데이터셋의 루트 폴더 경로. 이 폴더 안에는 `train`, `val` 등의 하위 폴더가 있어야 합니다.
- `split`: 불러올 데이터 분할. `"train"`, `"val"`, `"test"` 중 하나를 지정합니다.
- `classes`: 클래스 이름의 리스트. 라벨 파일의 클래스 ID 순서와 일치해야 합니다.
