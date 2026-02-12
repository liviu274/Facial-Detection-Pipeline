# CAVA - Face Detection CNN

This project trains and evaluates a CNN-based face detector using a sliding window pipeline and non-maximal suppression. The main workflow lives in [CAVA-cnn-final.ipynb](CAVA-cnn-final.ipynb).

## Contents

- [CAVA-cnn-final.ipynb](CAVA-cnn-final.ipynb): end-to-end training, evaluation, and export
- [CAVA_Tema_2_documentation.pdf](CAVA_Tema_2_documentation.pdf): assignment documentation

## Requirements

- Python 3.9+ (recommended)
- numpy>=1.21.0
- opencv-python>=4.5.0
- torch>=1.10.0
- torchvision>=0.11.0
- matplotlib>=3.4.0
- tqdm>=4.62.0
- Pillow>=8.0.0

## Data layout

The notebook expects two zip archives:

- validare.zip
- antrenare.zip

When extracted, the structure should be:

```
local_data/
	antrenare/
		positive_patches/
		negative_patches_proper/
		negative_patches/        # optional hard negatives
	validare/
		validare/
		task1_gt_validare.txt
```

## Dataset

Download the required datasets from the [latest release](https://github.com/liviu274/Facial-Detection-Pipeline/releases/latest):
- `validare.zip`
- `antrenare.zip`

Place both files in your working directory before running the notebook.

## Running the notebook (Colab)

1. Upload validare.zip and antrenare.zip to your Google Drive root.
2. Open [CAVA-cnn-final.ipynb](CAVA-cnn-final.ipynb) in Colab.
3. Run the first cell to mount Drive and unzip data.
4. Run the remaining cells in order.

Notes:

- For best performance, enable GPU (CUDA) in Colab.
- If you already have a trained model, place best_face_detection_model.pth in the base directory and skip training.

## Running locally

1. Create a Python environment and install the requirements.
2. Place validare.zip and antrenare.zip next to the notebook or edit the paths in the first cell.
3. Run [CAVA-cnn-final.ipynb](CAVA-cnn-final.ipynb) top to bottom.

## Outputs

- best_face_detection_model.pth: best model saved during training
- fresh_face_detection_model.pth: last-epoch model if training without validation
- precizie_medie.png: precision-recall curve
- detections_all_faces.npy
- scores_all_faces.npy
- file_names_all_faces.npy

## Optional: hard negative mining

The last section can mine hard negatives from validation images and save them into:

```
local_data/antrenare/hard_negatives/
```

You can merge these into the training negatives set and retrain for improved robustness.

