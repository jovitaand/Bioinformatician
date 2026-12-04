# Bioinformatician

## Islet transcriptomics: control vs T2D candidate-gene pipeline

`analysis/islet_T2D_pipeline.ipynb` (Jupyter, R kernel) and `analysis/islet_T2D_pipeline.Rmd` (RStudio) contain the same pipeline. For a GEO series, they:

1. loads the libraries
2. downloads the supplementary count matrix and the sample metadata from GEO
3. explores the data: columns, groups, and how count columns match metadata rows
4. runs QC as in Wigger et al. 2021 (detected genes, top gene INS / PRSS1 / MALAT1, INS-restricted cohort, sex inference)
5. normalises (DESeq2 size factors + VST) and applies the gene filter (mean raw count >= 5)
6. builds a Seurat object with every sample and all its metadata
7. runs PCA, clustering and UMAP
8. annotates clusters with an islet marker dot plot, marker scores, `FindAllMarkers` and a Human Protein Atlas cross-reference, then stops at a checkpoint of questions for you to answer
9. tests control vs T2D at donor level with limma-voom (as in the paper) for the candidate genes: ERG, PECAM1/CD31, CDH5/VE-cadherin, NOS3/eNOS, VCAM1, ICAM1, HIF1A, ANGPT2

Figures go to `results/<GSE>/figures/`, tables to `results/<GSE>/tables/`, and the Seurat object to `results/<GSE>/<GSE>_seurat_object.rds`.

### Run it

**Jupyter:** the R kernel must be installed once, from R:

```r
install.packages("IRkernel"); IRkernel::installspec()
```

Then open `analysis/islet_T2D_pipeline.ipynb`, choose the **R** kernel and run the cells in order.
In the notebook, change the settings in the `params <- list(...)` cell near the top.

**RStudio:** knit the `.Rmd`, or from the console:

```r
rmarkdown::render("analysis/islet_T2D_pipeline.Rmd")
```

### Re-use it for another GEO series

Change the settings (the `params` cell in the notebook, or the YAML header in the `.Rmd`): `gse`, `counts_pattern`, `sample_id_regex`, `group_column`, `group_levels`, `control_label`, `case_label`, `ins_subset_column`.
You can also pass them without editing the file:

```r
rmarkdown::render("analysis/islet_T2D_pipeline.Rmd",
                  params = list(gse = "GSExxxxx", counts_pattern = "counts", sample_id_regex = "..."))
```

GSE164416 is bulk RNA-seq: one column = one donor's islets, so clusters are clusters of samples.
For a single-cell series, use the Appendix chunk (cell QC, clustering and true donor-level pseudobulk).

## GSE38642 (Affymetrix microarray)

`analysis/GSE38642_microarray_pipeline.ipynb` / `.Rmd` run the same steps for **microarray** data (Affymetrix HuGene 1.0 ST, 63 islet donors: 54 ND, 9 T2D).
The RNA-seq steps are swapped for their microarray equivalents:

- CEL files are normalised with RMA (`oligo`), and array QC uses raw intensities, RLE and NUSE.
- The expression filter uses a log2 RMA floor instead of read counts.
- Control vs T2D is tested with limma on log2 values, adjusted for age, sex and BMI (all three are on GEO).
- The restricted cohort is a "QC-clean" cohort: it drops samples that are array-QC outliers, poorly correlated with the other arrays, sex-mismatched or exocrine-contaminated.

Set `expr_source = "series_matrix"` to use the authors' own RMA values instead of the CEL files.

Extra packages for this notebook (once):

```r
BiocManager::install(c("oligo", "pd.hugene.1.0.st.v1", "hugene10sttranscriptcluster.db"))
```

## Converting `.Rmd` to `.ipynb`

```bash
python3 tools/rmd2ipynb.py analysis/<file>.Rmd analysis/<file>.ipynb
```

## GSE38642 results (real data)

`results/GSE38642/` holds the figures, tables and HTML report from running
`analysis/GSE38642_microarray_pipeline.Rmd` on the authors' RMA values (63 donors: 54 ND, 9 T2D).

`resources/GPL6244_annotation.csv` maps HuGene 1.0 ST transcript clusters to gene symbols
(Ensembl BioMart, unique non-junk gene per probe; INS added manually = 7945688). Pass it as
`annotation_file` when the GPL table or `hugene10sttranscriptcluster.db` is not available.
Note: GPL6244 has no XIST probe, so the sex check uses chrY genes only.
