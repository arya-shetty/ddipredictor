# DDI Severity Prediction System - LaTeX Report

This directory contains the complete academic project report in LaTeX format for the **Hierarchical Drug-Drug Interaction Severity Prediction System with LLM-Enhanced Explanations**.

## Directory Structure

```
report_ddi/
├── main.tex                    # Main LaTeX document
├── image.png                   # RV College logo
├── sections/                   # Report sections
│   ├── certificate.tex         # Certificate page
│   ├── declaration.tex         # Declaration page  
│   ├── acknowledgements.tex    # Acknowledgements
│   ├── abstract.tex            # Abstract
│   ├── abbreviations.tex       # List of abbreviations
│   ├── chapter1_introduction.tex      # Chapter 1
│   ├── chapter2_literature_survey.tex # Chapter 2
│   ├── chapter3_design.tex            # Chapter 3
│   ├── chapter4_implementation.tex    # Chapter 4
│   ├── chapter5_results.tex           # Chapter 5
│   ├── chapter6_conclusion.tex        # Chapter 6
│   ├── references.tex          # References
│   └── appendix.tex            # Appendix
└── README.md                   # This file
```

## Prerequisites

You need a LaTeX distribution installed on your system:

### Windows
- Install [MiKTeX](https://miktex.org/download) or [TeX Live](https://www.tug.org/texlive/)

### macOS
- Install [MacTeX](https://www.tug.org/mactex/)

### Linux
```bash
sudo apt-get install texlive-full  # Ubuntu/Debian
sudo yum install texlive           # Fedora/RHEL
```

## Compilation Instructions

### Method 1: Using pdflatex (Recommended)

```bash
# Navigate to the report directory
cd report_ddi

# Compile the document (run 3 times for proper TOC and references)
pdflatex main.tex
pdflatex main.tex
pdflatex main.tex

# The output will be main.pdf
```

### Method 2: Using latexmk (Automated)

```bash
cd report_ddi
latexmk -pdf main.tex

# Clean auxiliary files
latexmk -c
```

### Method 3: Using Overleaf (Online)

1. Go to [Overleaf](https://www.overleaf.com)
2. Create a new blank project
3. Upload all files maintaining the directory structure
4. Click "Recompile" to generate the PDF

## Customization

Before compiling, update the following placeholders in `main.tex`:

- **Student Names**: Replace `[Student Name]` with actual names
- **USN Numbers**: Replace `[USN]` with actual university seat numbers
- **Guide Name**: Replace `[Guide Name]` with project guide's name
- **Designation**: Replace `[Designation]` with guide's designation

Example:
```latex
\textbf{Aditya Sharma (1RV21IS001)}\par
\vspace{0.2cm}
\textbf{Priya Patel (1RV21IS002)}\par
```

## Report Specifications

- **Total Pages**: Approximately 35-40 pages
- **Font**: Times New Roman 12pt
- **Line Spacing**: 1.5
- **Margins**: 1 inch all sides
- **Format**: IEEE style references
- **Chapters**: 6 main chapters + appendix

## Chapter Overview

1. **Introduction** - Problem statement, objectives, scope, motivation
2. **Literature Survey** - Review of existing DDI prediction systems, requirements
3. **Design** - System architecture, methodology, dataset description
4. **Implementation** - Code implementation, tools, testing
5. **Results** - Performance evaluation, benchmarking, analysis
6. **Conclusion** - Summary, limitations, future work

## Troubleshooting

### Missing Packages Error

If you get "File X.sty not found" errors, install missing packages:

**MiKTeX (Windows)**:
- Packages install automatically on first compilation
- Or use MiKTeX Console to install manually

**TeX Live (Linux/Mac)**:
```bash
sudo tlmgr update --all
sudo tlmgr install <package-name>
```

### Compilation Errors

1. **Missing image**: Ensure `image.png` is in the same directory as `main.tex`
2. **Cross-reference errors**: Run pdflatex 2-3 times
3. **Unicode errors**: Ensure all `.tex` files are UTF-8 encoded

### Common Packages Required

All required packages are standard in full LaTeX distributions:
- graphicx, hyperref, geometry, float
- titlesec, setspace, fancyhdr, array
- enumitem, tcolorbox, times, longtable
- booktabs, tabularx, eso-pic, transparent
- listings, xcolor, caption, tikz, amsmath

## Output Files

After successful compilation:
- **main.pdf** - Final report (keep this)
- main.aux, main.log, main.toc, etc. - Auxiliary files (can delete)

## Cleaning Up

To remove auxiliary files:

```bash
# Manual cleanup
rm *.aux *.log *.toc *.lof *.lot *.out *.fls *.fdb_latexmk *.synctex.gz

# Using latexmk
latexmk -c
```

## Contact

For issues or questions related to the report content, please refer to the project repository:
https://github.com/[your-repo]/ddipredictor

## License

This report template follows RV College of Engineering formatting guidelines for academic project reports.

---

**Generated**: January 2026  
**Project**: Hierarchical DDI Severity Prediction System  
**Department**: Information Science and Engineering, RVCE
