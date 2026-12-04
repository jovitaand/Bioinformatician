# Bioinformatician

## Islet transcriptomics: control vs T2D candidate-gene pipeline

`analysis/islet_T2D_pipeline.Rmd`: an R Markdown notebook that, for a GEO series:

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

```r
rmarkdown::render("analysis/islet_T2D_pipeline.Rmd")
```

### Re-use it for another GEO series

Change the `params:` in the YAML header: `gse`, `counts_pattern`, `sample_id_regex`, `group_column`, `group_levels`, `control_label`, `case_label`, `ins_subset_column`.
You can also pass them without editing the file:

```r
rmarkdown::render("analysis/islet_T2D_pipeline.Rmd",
                  params = list(gse = "GSExxxxx", counts_pattern = "counts", sample_id_regex = "..."))
```

GSE164416 is bulk RNA-seq: one column = one donor's islets, so clusters are clusters of samples.
For a single-cell series, use the Appendix chunk (cell QC, clustering and true donor-level pseudobulk).
