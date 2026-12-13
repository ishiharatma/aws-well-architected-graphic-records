# AWS Well-Architected Graphic Records

A visual guide to the AWS Well-Architected Framework through graphic recordings. This repository hosts a collection of visual materials that help users intuitively understand AWS design principles and best practices.

## 🌐 Website

Visit our GitHub Pages site: [https://ishiharatma.github.io/aws-well-architected-graphic-records](https://ishiharatma.github.io/aws-well-architected-graphic-records)

> **Note for English readers:** The site is written in Japanese only. Please use your browser's built-in translation feature (for example, in Chrome, Edge or Safari) to read it in English.

*[日本語版 README はこちら](README.ja.md)*

## 📋 About

This project provides graphic recordings (in Japanese) that visualize Cloud Foundations and the six pillars of the AWS Well-Architected Framework (November 16, 2026 revision), covering all 261 best practices:

- Cloud Foundations
- Operational Excellence
- Security
- Reliability
- Performance Efficiency
- Cost Optimization
- Sustainability

These visual materials aim to make AWS best practices more accessible and easier to understand for architects, developers, and decision-makers.

## 🖼️ Preview

![Sample Graphic Recording](docs/images/sample-preview.png)

## 🗂️ Structure

| Path | Contents |
| --- | --- |
| `docs/index.html` | Top page (current version) |
| `docs/00-cloud-foundations/` to `docs/06-sustainability/` | Pillar, question, and best practice pages |
| `docs/v1/` | Archive of the previous version (based on the February 2025 framework) |
| `tools/wa_build/` | Page generator ([usage](tools/wa_build/README.md), in Japanese) |

Page content is a summarized Japanese translation of the official English documentation. Follow the official documentation link on each page for the authoritative text.

## 🔧 Regenerating pages

```bash
python3 tools/wa_build/generate.py
```


## 📜 License

This project is licensed under the [MIT License](LICENSE).

## 👏 Acknowledgements

- AWS for creating the comprehensive Well-Architected Framework

---

*These graphic recordings are intended as educational resources and are not official AWS documentation.*
