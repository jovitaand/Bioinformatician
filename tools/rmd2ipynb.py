# Convert an R Markdown notebook into a Jupyter notebook (R kernel).
# Usage: python3 tools/rmd2ipynb.py analysis/file.Rmd analysis/file.ipynb
import re, sys, nbformat
src, dst = sys.argv[1], sys.argv[2]
text = open(src).read()
yaml_end = text.index("\n---", 4)
yaml, body = text[4:yaml_end], text[yaml_end + 4:]

# ---- params block -> R list() ----
plines = yaml[yaml.index("params:") + 8:].splitlines()
entries = []
for ln in plines:
    m = re.match(r"\s+(\w+):\s*(.*)$", ln)
    if not m: continue
    key, rest = m.groups()
    comment = ""
    # the value ends at its closing quote (if quoted); a "#" after that starts the comment
    start = rest.index('"', 1) + 1 if rest.startswith('"') else 0
    cm = re.search(r"\s+#\s*(.*)$", rest[start:])
    if cm:
        comment = cm.group(1); rest = rest[:start + cm.start()].strip()
    val = rest[3:].strip() if rest.startswith("!r") else rest
    entries.append((key, val, comment))
w = max(len(k) for k, _, _ in entries)
plist = ",\n".join(f"  {k.ljust(w)} = {v}" for k, v, _ in entries)
comments = "\n".join(f"#   {k}: {c}" for k, _, c in entries if c)
params_cell = ("# ==== SETTINGS: change these to re-use the notebook for another GEO series ====\n"
               + comments + "\nparams <- list(\n" + plist + "\n)\nstr(params)")

title = re.search(r'title:\s*"(.*)"', yaml).group(1)
subtitle = re.search(r'subtitle:\s*"(.*)"', yaml)
cells = [nbformat.v4.new_markdown_cell(f"# {title}\n\n*{subtitle.group(1) if subtitle else ''}*\n\n"
         "R notebook: select the **R** kernel (IRkernel). Run the cells from top to bottom.")]

# ---- split body into markdown and chunks ----
parts = re.split(r"```\{r([^}]*)\}\n(.*?)\n```", body, flags=re.S)
first_code = True
for i in range(0, len(parts), 3):
    md = parts[i].strip()
    if md:
        md = re.sub(r"^# ", "## ", md, flags=re.M) if False else md
        md = md.replace("in the YAML header", "in the SETTINGS cell")
        md = md.replace("Run the install block **once** (it is set to `eval=FALSE`).",
                        "Run the install cell **once**: remove the leading `# ` from its lines first.")
        md = md.replace("Change `eval=FALSE` to `TRUE` and fill in the file and column names.",
                        "Uncomment the cell below and fill in the file and column names.")
        cells.append(nbformat.v4.new_markdown_cell(md))
    if i + 2 >= len(parts): break
    opts, code = parts[i + 1].strip(), parts[i + 2]
    label = opts.split(",")[0].strip()
    if label == "setup":
        continue
    if "eval=FALSE" in opts.replace(" ", ""):
        code = "# Not run automatically. Remove the '#' signs (or select and run) when you need it.\n" + \
               "\n".join(("# " + l) if l.strip() else l for l in code.splitlines())
    fw = re.search(r"fig\.width\s*=\s*([\d.]+)", opts); fh = re.search(r"fig\.height\s*=\s*([\d.]+)", opts)
    size = f"options(repr.plot.width = {fw.group(1) if fw else 8}, repr.plot.height = {fh.group(1) if fh else 6})\n"
    if label == "libraries":
        cells.append(nbformat.v4.new_code_cell(params_cell))
        code = code.replace("suppressPackageStartupMessages({",
                            "options(repr.plot.res = 120, warn = 1)\nsuppressPackageStartupMessages({", 1)
    elif label not in ("install",) and "eval=FALSE" not in opts.replace(" ", "") and (fw or fh or re.search(r"(Plot|ggplot|pheatmap|DimPlot|Elbow)", code)):
        code = size + code
    cells.append(nbformat.v4.new_code_cell(code.rstrip()))

nb = nbformat.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"name": "ir", "display_name": "R", "language": "R"},
    "language_info": {"name": "R"}})
nbformat.write(nb, dst)
print(len(cells), "cells")
