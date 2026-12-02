# Product image attribute extraction

**Tanmay Khade · B.Tech. Computer Science and Engineering, VIT Vellore**

Final-year project with **Aryan Sharma**, supervised by **Dr. Shashank Mouli Satapathy**.

Extracting measurements such as weight, dimensions, voltage, and volume from e-commerce images and turning them into structured text that can be searched and processed.

![Illustrative product-label example: 65 mm becomes 65.0 millimetre](assets/product-attribute-example.png)

*Illustrative example of the output format; not an evaluation result.*

## Why this project

Product listings often contain specifications only in images. Recovering those values as text can make the information easier to search and more accessible. Our capstone, *Product Image Feature Extraction Using Text-Region-Aware Multi-Modal Transformer Network*, compared OCR and vision-language approaches to this task.

## What I worked on

- Implemented and evaluated the PaddleOCR, MiniCPM-V, and Donut pipelines.
- Developed regular-expression post-processing to extract numerical values and standardise units.
- Compared outputs with and without post-processing and examined processing time alongside character error rate (CER).
- Identified cases where string differences did not reflect whether the extracted measurement was correct.

## Three extraction pipelines

| Approach | Method | Curated notebook |
| --- | --- | --- |
| OCR baseline | PaddleOCR reads the image text; unit rules select attribute candidates. | [PaddleOCR](paddleocr.ipynb) |
| Vision-language VQA | MiniCPM-V answers a question about the requested attribute. | [MiniCPM-V](minicpm-v.ipynb) |
| Document VQA | Donut produces an answer directly from the image and question. | [Donut](donut-docvqa.ipynb) |

Each pipeline produces a numerical value and unit. [normalization.py](normalization.py) contains the shared post-processing code used by these curated examples.

## Try the quick demo

The [normalisation demo](normalization-demo.ipynb) uses illustrative response strings. It runs without model downloads, images, or an external dataset.

```bash
python -m pip install -r requirements.txt
jupyter lab normalization-demo.ipynb
```

Open the notebook and run its cells. Examples include `65 mm` becoming `65.0 millimetre` and `12V` becoming `12.0 volt`.

## Run the model notebooks

Place the labelled Amazon ML Challenge 2024 training CSV at `data/train.csv`. It must contain `image_link`, `group_id`, `entity_name`, and `entity_value`. The notebooks sample product groups and fetch images from the supplied URLs. The dataset and model weights are not included.

Use separate environments as needed for the model dependencies:

- **PaddleOCR:** the curated notebook uses the PaddleOCR 2.x API and requires a compatible PaddlePaddle 2.x installation.
- **MiniCPM-V:** the example uses [MiniCPM-V 2.6 INT4](https://huggingface.co/openbmb/MiniCPM-V-2_6-int4). Follow the checkpoint's CUDA and dependency requirements. Loading its custom code executes code from the model repository.
- **Donut:** install `torch transformers sentencepiece` and use the [Donut DocVQA checkpoint](https://huggingface.co/naver-clova-ix/donut-base-finetuned-docvqa).

Shared notebook dependencies are in [requirements.txt](requirements.txt); this file does not replace model-specific installation instructions.

## Evaluation and what I learned

The notebooks compare raw and standardised answers using CER. This is useful for character-level errors, but it does not fully measure attribute correctness: `65 mm` and `6.5 cm` express the same measurement while having different strings.

A follow-up evaluation would compare values after converting units, allow a numerical tolerance, and separately track missing or incompatible units. The demo also exposes an original fallback that supplies a default unit when a model omits one; this can make an incomplete answer appear valid.

The project compared extraction quality and processing time. These curated notebooks are not a reproduction of every original experiment. Runtime and accuracy figures depend on the checkpoint, hardware, sample, and evaluation procedure, so no new aggregate benchmark is claimed here.

## Original experiments and collaboration

This repository combines cleaned excerpts from my local project notebooks with the [original experimental notebooks](archive/) from the shared [project repository maintained by Aryan Sharma](https://github.com/sharma-aryan-1/prod-img-feat-extract).

The archive preserves the original code cells, with outputs and environment-specific metadata removed. The smaller notebooks in the root are organised for inspection and use local dataset paths. [Archive notes](archive/README.md) explain the difference. Aryan is credited as my project collaborator throughout.

## Scope

The experiments focus on numerical product specifications in English-language or numeric-only images. They do not establish performance for other languages, arbitrary product descriptions, or unseen domain-specific abbreviations. Recovering structured attributes also does not replace the original images when visual information is required.
