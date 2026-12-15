# Reproducing data in "Virtual histological staining of unlabeled autopsy tissue" with a random number generator

**Summary**

- 95 cells of the Fig. 6 Source Data file (`SD_FIG6.xlsx`, Sheet1) equal draws of MATLAB's default random stream (`rng(0); randn`). All 95 lie in the last 30 of its 100 rows (sheet rows 72-101), in five of its six columns: SSIM (21 cells), `# of nuclei (VS)` (15), `# of nuclei (HS)` (22), `Average nuclei size (VS)` (22) and `Average nuclei size (HS)` (15).
- Each column is `mean + SD × z` over its own 30-draw stretch of one stream. For SSIM and both nuclei counts, the mean and SD are exactly those of the same column's first 70 rows (sheet rows 2-71). Counts are rounded to integers.
- The paper presents these values as measurements of "n = 100 test sample fields-of-view (FOVs)" (Fig. 6 legend), "where 70 FOVs were from the seven non-COVID-19 pneumonia lung tissue samples, and 30 FOVs were from the three COVID-19-induced pneumonia lung tissue samples" (Results, "Quantitative evaluation of autopsy virtual staining results based on digital image analysis"). It does not say that any values were simulated.
- Most of the other cells in rows 72-101 differ from the draw at their row by a round amount (for example +0.005 in SSIM, +20 or −21 in nuclei size). PSNR is the only column of those rows that no generator reproduces.
- The P values printed in Fig. 6 (0.0751 and 0.1318, "two-tailed paired t-test") are not what a paired t-test on the source data gives (4.4e-5 and 0.176).

## Paper

Yuzhu Li, Nir Pillar, Jingxi Li, Tairan Liu, Di Wu, Songyu Sun, Guangdong Ma, Kevin de Haan, Luzhe Huang, Yijie Zhang, Sepehr Hamidi, Anatoly Urisman, Tal Keidar Haran, William Dean Wallace, Jonathan E. Zuckerman, Aydogan Ozcan. "Virtual histological staining of unlabeled autopsy tissue". *Nature Communications* 15, 1684 (2024). https://doi.org/10.1038/s41467-024-46077-2 · [Europe PMC](https://europepmc.org/article/PMC/PMC10891155)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's Source Data file `41467_2024_46077_MOESM4_ESM.zip` from the article page (https://doi.org/10.1038/s41467-024-46077-2, "Source data") or from the PMC Open Access copy at https://pmc-oa-opendata.s3.amazonaws.com/PMC10891155.1/41467_2024_46077_MOESM4_ESM.zip. Unzip it and open `Source Data/SD_FIG6.xlsx`, sheet `Sheet1`. The reproduced cells are in rows 72-101 of columns A (`SSIM`), C (`# of nuclei (VS)`), D (`# of nuclei (HS)`), E (`Average nuclei size (VS)`) and F (`Average nuclei size (HS)`); `compare.csv` names each one. `PMC10891155-SD_FIG6.csv` in this repository is a transcription of the whole sheet (rows 2-101, all six columns, with the sheet row number), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2024-PMC10891155-10.1038--s41467-024-46077-2-autopsy-staining-nuclei.git
   cd Nature-Communications-2024-PMC10891155-10.1038--s41467-024-46077-2-autopsy-staining-nuclei
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay needs only NumPy. It rebuilds MATLAB's `randn` (a ziggurat algorithm) on the Mersenne Twister words of NumPy's legacy `RandomState(5489)`, which is the generator behind MATLAB's `rng(0)` / `rng('default')`; that stream has not changed between NumPy versions. `replay.m` runs the same recipe in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   first draws: 0.5377 1.8339 -2.2588 0.8622  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)
   # of nuclei (VS): 15 of 30 cells in rows 72-101 reproduced (15 claimed; draws 210-239, 3264.3571428571427 + 888.9970091033024 * z, rounded)
   SSIM: 21 of 30 cells in rows 72-101 reproduced (21 claimed; draws 260-289, 0.8192772756428571 + 0.041823274794515905 * z)
   # of nuclei (HS): 22 of 30 cells in rows 72-101 reproduced (22 claimed; draws 300-329, 3467.614285714286 + 999.117774503683 * z, rounded)
   Average nuclei size (VS): 22 of 30 cells in rows 72-101 reproduced (22 claimed; draws 390-419, 345.383396714 + 12.378029466 * z)
   Average nuclei size (HS): 15 of 30 cells in rows 72-101 reproduced (15 claimed; draws 600-629, 348.17350014 + 22.94414985 * z)
   largest |published - generated| among claimed cells: SSIM 5.6e-16, Average nuclei size (VS) 5.0e-08, Average nuclei size (HS) 5.0e-08

   95 of 95 claimed cells reproduced.
   ```
   Success is the last line `95 of 95 claimed cells reproduced.` and exit status 0. The script writes `compare.csv` with the published value, the exact generated value and their difference for every cell of rows 72-101 in the five columns.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng(0);
   z = randn(420, 1);
   size_vs = 345.383396714 + 12.378029466 * z(395:399);
   fprintf('%.7f\n', size_vs)
   ```
   It prints the five values below. (GNU Octave's own `randn` is a different algorithm; in Octave, replace the first two lines with `z = zig_randn_from_state(420, 'mt19937_seed5489_state.txt');` inside this repository. The output below is from that Octave run.)

   | printed | published cell (`Average nuclei size (VS)`) |
   |---|---|
   | 334.1349171 | E76 = 334.1349171 |
   | 342.7852813 | E77 = 342.7852813 |
   | 324.3548070 | E78 = 324.354807 |
   | 352.9042945 | E79 = 352.9042945 |
   | 343.9252860 | E80 = 343.925286 |
6. **The other language.**
   ```
   octave --no-gui --quiet replay.m
   ```
   Its last line is `95 of 95 claimed cells reproduced.`

## Dataset

Fig. 6 shows four box plots: SSIM and PSNR between virtually and histochemically stained images, and the number of nuclei per FOV and the average nuclei size, each for virtually stained (VS) and histochemically stained (HS) images. The legend says: "These box plots show the distributions of different metrics quantified using n = 100 test sample fields-of-view (FOVs) that have well-stained histochemical ground truth corresponding to well-preserved tissue regions, each with an area of 1.3 × 1.3 mm 2 (8000 × 8000 pixels)." It ends "P values were calculated using a two-tailed paired t-test." and "Source data are provided as a Source Data file."

The Results describe the 100 FOVs: "we then randomly selected a set of 100 FOVs, where 70 FOVs were from the seven non-COVID-19 pneumonia lung tissue samples, and 30 FOVs were from the three COVID-19-induced pneumonia lung tissue samples." The text then uses the plotted P values: "there is no statistically significant difference ( P > 0.05) between the virtually stained and histochemically stained H&E images in terms of the distribution of nuclei number and size."

`SD_FIG6.xlsx` has 100 data rows and six columns with no FOV identifiers. The search terms `simulat`, `synthetic`, `seed`, `hypothetic` and `illustrat` find nothing about these values; the sentences with "random" describe the random selection of FOVs, cases and training data, and the random mixing, flipping and rotating of images for the pathologists.

## Finding

```matlab
% Fig. 6 Source Data, Sheet1: the last 30 rows (sheet rows 72-101)
rng(0);                  % MATLAB's default generator: Mersenne Twister, seed 5489
z = randn(630, 1);       % 630 standard normal draws, used below in stream order

% '# of nuclei (VS)': z(211:240), draws 210-239 counting from 0
% constants = mean and SD of the column's rows 2-71; counts rounded to integers
nuclei_vs = round(3264.3571428571427 + 888.9970091033024 * z(211:240));

% 'SSIM': z(261:290), draws 260-289; constants = mean and SD of rows 2-71
ssim = 0.8192772756428571 + 0.041823274794515905 * z(261:290);

% '# of nuclei (HS)': z(301:330), draws 300-329; constants = mean and SD of rows 2-71
nuclei_hs = round(3467.614285714286 + 999.117774503683 * z(301:330));

% 'Average nuclei size (VS)': z(391:420), draws 390-419
size_vs = 345.383396714 + 12.378029466 * z(391:420);

% 'Average nuclei size (HS)': z(601:630), draws 600-629
size_hs = 348.17350014 + 22.94414985 * z(601:630);

% one line per sheet row 72-101: SSIM, nuclei VS, nuclei HS, size VS, size HS
for i = 1:30
  fprintf('%.15g, %d, %d, %.7f, %.7f\n', ssim(i), nuclei_vs(i), nuclei_hs(i), size_vs(i), size_hs(i));
end
```

- **Distributions.** Each column is a normal distribution with the column's own centre and spread. For SSIM and the two counts the constants are, to the last bit, the mean and sample SD (n − 1) of the same column's sheet rows 2-71 (`checks.py` item 1). For the two size columns the fitted constants are close to those of rows 2-71 (differences 1.4e-7 and 6.4e-8 for VS; 3.3e-4 and 1.2e-4 for HS).
- **Stream positions.** One stream read in order: `# of nuclei (VS)` uses draws 210-239, SSIM 260-289, `# of nuclei (HS)` 300-329, `Average nuclei size (VS)` 390-419 and `Average nuclei size (HS)` 600-629. Draws 0-209 and the gaps between the blocks are not used by any published cell that we found.
- **Rows.** Sheet row 72 + i takes the block's draw i (0-based), with one exception: in `# of nuclei (VS)`, 8 reproduced cells sit at their own row and 7 sit one or more rows from the draw that reproduces them (row 73 = draw 210, row 87 = 213, row 88 = 214, row 89 = 226, row 92 = 231, row 98 = 232, row 99 = 238).
- **Precision.** SSIM is stored at 14-15 significant digits and agrees with the generated value to within 5.6e-16; the size columns agree at the 7 printed decimals; the counts equal the rounded generated values.
- **Not every cell.** Of the 150 cells in rows 72-101 of these five columns, 95 reproduce. The others are listed under "Not explained".
- No derived columns: none of the six columns is computed from the others.
- The paper does not say these values were simulated or generated.

Run and check it as described under "How to reproduce".

## Published vs generated values

Rows 72-101 from `compare.csv` (built by `readme_table.py`). Generated values are rounded as the sheet prints them; a generated value in *italics* does not reproduce the published cell. In `# of nuclei (VS)` the generated value of a non-reproduced cell is the draw at the cell's own row.

<table>
<tr><th rowspan=2>sheet row</th><th colspan=2>SSIM</th><th colspan=2># of nuclei (VS)</th><th colspan=2># of nuclei (HS)</th><th colspan=2>Average nuclei size (VS)</th><th colspan=2>Average nuclei size (HS)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>72</td><td>0.861103094111762</td><td>0.861103094111762</td><td>3560</td><td><i>2791</i></td><td>3547</td><td>3547</td><td>317.4728136</td><td><i>338.4728136</i></td><td>359.0917168</td><td>359.0917168</td></tr>
<tr><td>73</td><td>0.749676467502202</td><td>0.749676467502202</td><td>2791</td><td>2791</td><td>2520</td><td>2520</td><td>341.5285142</td><td>341.5285142</td><td>350.5759785</td><td><i>380.5759785</i></td></tr>
<tr><td>74</td><td>0.79960009792584</td><td><i>0.7946000979</i></td><td>2486</td><td>2486</td><td>3239</td><td><i>3879</i></td><td>337.3277972</td><td><i>338.3277972</i></td><td>348.6922326</td><td>348.6922326</td></tr>
<tr><td>75</td><td>0.807647721711193</td><td>0.807647721711193</td><td>3685</td><td><i>2834</i></td><td>4144</td><td>4144</td><td>337.0868358</td><td><i>332.6868358</i></td><td>347.0751772</td><td>347.0751772</td></tr>
<tr><td>76</td><td>0.836956630156725</td><td>0.836956630156725</td><td>3743</td><td><i>2631</i></td><td>4325</td><td>4325</td><td>334.1349171</td><td>334.1349171</td><td>347.2091774</td><td><i>387.2091774</i></td></tr>
<tr><td>77</td><td>0.749424012894665</td><td>0.749424012894665</td><td>2220</td><td>2220</td><td>2777</td><td>2777</td><td>342.7852813</td><td>342.7852813</td><td>336.4785982</td><td>336.4785982</td></tr>
<tr><td>78</td><td>0.839002567679093</td><td>0.839002567679093</td><td>3193</td><td><i>3093</i></td><td>3217</td><td><i>3917</i></td><td>324.354807</td><td>324.354807</td><td>348.1079955</td><td>348.1079955</td></tr>
<tr><td>79</td><td>0.768552033927113</td><td>0.768552033927113</td><td>3021</td><td>3021</td><td>3568</td><td>3568</td><td>352.9042945</td><td>352.9042945</td><td>369.2790683</td><td>369.2790683</td></tr>
<tr><td>80</td><td>0.822045560226782</td><td>0.822045560226782</td><td>3569</td><td><i>4625</i></td><td>4293</td><td>4293</td><td>343.925286</td><td>343.925286</td><td>351.6107342</td><td>351.6107342</td></tr>
<tr><td>81</td><td>0.854560935238162</td><td><i>0.8465609352</i></td><td>3602</td><td><i>3043</i></td><td>3203</td><td><i>4003</i></td><td>354.0376239</td><td>354.0376239</td><td>359.9085036</td><td><i>380.4085036</i></td></tr>
<tr><td>82</td><td>0.83295599452439</td><td>0.83295599452439</td><td>2318</td><td>2318</td><td>4365</td><td>4365</td><td>348.7211155</td><td>348.7211155</td><td>371.9005397</td><td>371.9005397</td></tr>
<tr><td>83</td><td>0.854456554192301</td><td><i>0.8645565542</i></td><td>3650</td><td><i>4690</i></td><td>3249</td><td><i>3336</i></td><td>351.5016965</td><td>351.5016965</td><td>359.9633325</td><td><i>354.8633325</i></td></tr>
<tr><td>84</td><td>0.860354715113115</td><td><i>0.8613547151</i></td><td>3112</td><td><i>4362</i></td><td>3251</td><td><i>3321</i></td><td>327.025281</td><td>327.025281</td><td>330.3298683</td><td>330.3298683</td></tr>
<tr><td>85</td><td>0.793254182509253</td><td><i>0.7920541825</i></td><td>3860</td><td><i>3060</i></td><td>4474</td><td>4474</td><td>349.7545341</td><td><i>332.7545341</i></td><td>345.1758603</td><td><i>361.1758603</i></td></tr>
<tr><td>86</td><td>0.83002820595284</td><td>0.83002820595284</td><td>1925</td><td>1925</td><td>2346</td><td><i>1346</i></td><td>359.8504793</td><td><i>339.8504793</i></td><td>316.4504331</td><td>316.4504331</td></tr>
<tr><td>87</td><td>0.799780303135771</td><td><i>0.7797803031</i></td><td>2834</td><td>2834</td><td>2851</td><td><i>2963</i></td><td>347.740754</td><td><i>346.740754</i></td><td>333.7827637</td><td><i>353.7827637</i></td></tr>
<tr><td>88</td><td>0.768995751092419</td><td><i>0.7639957511</i></td><td>2631</td><td>2631</td><td>2198</td><td>2198</td><td>359.3549298</td><td>359.3549298</td><td>366.7224412</td><td>366.7224412</td></tr>
<tr><td>89</td><td>0.854956524796459</td><td><i>0.8579565248</i></td><td>3126</td><td>3126</td><td>3085</td><td>3085</td><td>341.7942257</td><td>341.7942257</td><td>333.0615608</td><td><i>353.0615608</i></td></tr>
<tr><td>90</td><td>0.81927936049443</td><td>0.81927936049443</td><td>3910</td><td><i>3032</i></td><td>4116</td><td>4116</td><td>360.9989087</td><td>360.9989087</td><td>368.3569448</td><td>368.3569448</td></tr>
<tr><td>91</td><td>0.816980386785731</td><td>0.816980386785731</td><td>3659</td><td>3659</td><td>4293</td><td>4293</td><td>351.268219</td><td>351.268219</td><td>344.9537824</td><td><i>394.9537824</i></td></tr>
<tr><td>92</td><td>0.857383601647074</td><td>0.857383601647075</td><td>2153</td><td>2153</td><td>2454</td><td>2454</td><td>359.9166485</td><td>359.9166485</td><td>359.9723447</td><td><i>369.3723447</i></td></tr>
<tr><td>93</td><td>0.844144713007935</td><td>0.844144713007935</td><td>3513</td><td><i>2153</i></td><td>2997</td><td>2997</td><td>346.9547513</td><td>346.9547513</td><td>344.297694</td><td><i>354.297694</i></td></tr>
<tr><td>94</td><td>0.833923835571174</td><td>0.833923835571174</td><td>3975</td><td><i>2422</i></td><td>3605</td><td>3605</td><td>348.2533098</td><td><i>337.2533098</i></td><td>342.8958779</td><td><i>362.8958779</i></td></tr>
<tr><td>95</td><td>0.871566876326438</td><td>0.871566876326438</td><td>3113</td><td><i>2606</i></td><td>3176</td><td>3176</td><td>327.0465954</td><td>327.0465954</td><td>346.3358999</td><td><i>357.9358999</i></td></tr>
<tr><td>96</td><td>0.858164115669161</td><td>0.858164115669161</td><td>2813</td><td>2813</td><td>3769</td><td>3769</td><td>347.3080441</td><td>347.3080441</td><td>318.0082871</td><td>318.0082871</td></tr>
<tr><td>97</td><td>0.829304960228446</td><td>0.829304960228446</td><td>2979</td><td>2979</td><td>3867</td><td>3867</td><td>355.5154497</td><td>355.5154497</td><td>336.6192987</td><td><i>338.6192987</i></td></tr>
<tr><td>98</td><td>0.788404113519991</td><td><i>0.7904041135</i></td><td>2422</td><td>2422</td><td>2538</td><td>2538</td><td>341.7617322</td><td>341.7617322</td><td>376.2729211</td><td>376.2729211</td></tr>
<tr><td>99</td><td>0.792027168640568</td><td>0.792027168640568</td><td>2858</td><td>2858</td><td>3291</td><td>3291</td><td>348.6895265</td><td><i>338.6895265</i></td><td>345.1734976</td><td><i>347.1734976</i></td></tr>
<tr><td>100</td><td>0.869134879757143</td><td>0.869134879757143</td><td>2572</td><td><i>2858</i></td><td>2337</td><td><i>1337</i></td><td>341.5630192</td><td>341.5630192</td><td>340.5367071</td><td><i>361.5367071</i></td></tr>
<tr><td>101</td><td>0.751865250375034</td><td>0.751865250375034</td><td>3609</td><td><i>4369</i></td><td>4612</td><td>4612</td><td>331.8097325</td><td>331.8097325</td><td>325.0802116</td><td>325.0802116</td></tr>
</table>

## Figure 6 compared with the source data

Fig. 6 is a raster image in the article PDF. `make_overlays.py` recomputes each box from `SD_FIG6.xlsx` (quartiles, median, whiskers at the most extreme values within 1.5 × IQR, as the legend states), reads the published box lines off the image with each panel's own tick marks, and writes `figure_comparison.csv`.

| panel | box lines compared | within 1.5 pixels | largest difference |
|---|---|---|---|
| SSIM | 5 | 5 | 0.0004 (0.8 pixel) |
| PSNR | 5 | 3 | 0.0435 dB (2.3 pixels), Q1 and median |
| # of Nuclei, VS | 5 | 5 | 15.5 (1.3 pixels) |
| # of Nuclei, HS | 5 | 4 | 36.5 (3.0 pixels), Q3 |
| Average size of nuclei, VS | 5 | 5 | 0.60 pixel² (1.2 pixels) |
| Average size of nuclei, HS | 5 | 5 | 0.23 pixel² (0.4 pixel) |

- **SSIM, both size panels and the VS count panel** plot boxes that agree with the file's 100 rows within the reading accuracy (one pixel is 0.0005 SSIM, 12.2 nuclei, 0.52 pixel²). In the overlay, the file's values beyond the whiskers sit on the plotted outliers, in the same number per box.
- **PSNR**: the published Q1 and median lie 0.043 dB (about 2.3 pixels) above those of the file; the other three lines agree.
- **# of Nuclei, HS**: the published Q3 lies 36.5 nuclei (3 pixels) below the file's 4102.5. The file's 75th and 76th sorted values are 4098 and 4116, so the usual quantile rules give 4098-4116, not about 4066.
- The figure therefore plots values that are the same as, or very close to, the file's, including the 95 reproduced cells.

## Figure overlays

Top: Fig. 6 as published. Bottom: the same figure with the file's box statistics as black dashed lines (open squares: file values beyond the whiskers), and the file's 100 values per box as short dashes in the right half of the box, red for the cells `replay.py` reproduces and blue for the others.

![Fig. 6: published, and with the SD_FIG6.xlsx values drawn on top](overlays/figure_6_overlay.png)

Fig. 6 of Li et al. 2024 (CC BY 4.0), with the SD_FIG6.xlsx values drawn on top.

## Supporting observations (`python checks.py`)

1. **Constants.** The generator constants for SSIM, `# of nuclei (VS)` and `# of nuclei (HS)` equal the mean and SD (n − 1) of the column's first 70 rows exactly (difference 0). For the size columns they differ by 1.4e-7 / 6.4e-8 (VS) and 3.3e-4 / 1.2e-4 (HS).
2. **Two number formats.** Rows 2-71 store SSIM with 8-9 decimals, PSNR with 5-8 and the sizes with 4-5. Rows 72-101 store SSIM with 14-15 decimals, PSNR with 12-13 and the sizes with 6-7.
3. **Round differences.** The cells of rows 72-101 that do not reproduce differ from the draw at their own row by +0.005, +0.008, −0.0101, −0.001, +0.0012, +0.02, +0.005, −0.003 and −0.002 (SSIM, exact to 12 decimals); −21, −1, +4.4, +17, +20, +1, +11 and +10 (`Average nuclei size (VS)`, exact to 7 decimals); −30, −40, −20.5, +5.1, −16, −20, −20, −50, −9.4, −10, −20, −11.6, −2, −2 and −21 (`Average nuclei size (HS)`); and, for `# of nuclei (HS)`, −639.7, −699.6, −800.3, −86.8, −69.5, +1000.2, −112.5 and +999.6, each within 0.5 of a whole number.
4. **Moved cells in `# of nuclei (VS)`.** 15 of the 30 published values in rows 72-101 equal a rounded draw of window 210-239. No other 30-draw window of draws 0-29999 (away from 180-240) matches more than 3 (mean 0.34).
5. **PSNR.** With the mean and SD of its rows 2-71 as constants, none of the 30 PSNR cells of rows 72-101 equals any of draws 0-29999 (within 1e-11). With free constants, no 30-draw window starting at draws 0-1199 puts more than the 2 defining cells on one line. The `rngdetect` screen (main index, 26,489 streams) of rows 72-101 finds only the SSIM, `# of nuclei (HS)` and `Average nuclei size (VS)` runs; its screen of rows 2-71 finds nothing (`screen/`).
6. **P values.** On all 100 rows, a paired t-test gives P = 4.4e-5 for the nuclei counts and 0.176 for the sizes; Fig. 6 prints 0.0751 and 0.1318. Student's and Welch's t-tests (0.062, 0.234), the Wilcoxon test, and the same tests on rows 2-71 or 72-101 alone do not give the printed values either.
7. **Means in the text.** "0.82 and 20.32" (SSIM and PSNR with network R, Discussion): the 100 rows give 0.8196 and 20.3246; rows 2-71 alone give 0.8193 and 20.3197.
8. **Row 57** holds `# of nuclei (VS)` = 3000, `# of nuclei (HS)` = 3000 and `Average nuclei size (VS)` = 340.00001.
9. **Figure comparison**: see the table above; 27 of 30 box lines agree within 1.5 pixels.

## Earlier version

The arXiv preprint (arXiv:2308.00920v1, August 2023, same title and authors) already describes the same 100 FOVs, 70 non-COVID-19 and 30 COVID-19, in the Results and shows the same Fig. 6 with the same P values (0.0751 and 0.1318). It has no source data, so its values cannot be compared.

## Not explained

- **55 cells of rows 72-101** in the five columns do not reproduce: 9 in SSIM, 15 in `# of nuclei (VS)`, 8 in `# of nuclei (HS)`, 8 in `Average nuclei size (VS)` and 15 in `Average nuclei size (HS)`. Most differ from the draw at their row by a round amount (item 3); why is not known.
- **PSNR, rows 72-101**: not reproduced by this stream or by any stream of the screen's index.
- **Rows 2-71**: not reproduced by any generator we tested.
- **Constants of the size columns.** They are close to, but not equal to, the mean and SD of the printed rows 2-71; the HS difference (3.3e-4 in the mean) is larger than the rounding of those rows to 5 decimals allows (at most 5e-6).
- **Unused draws**: draws 0-209, 240-259, 290-299, 330-389 and 420-599 appear in no published cell that we found.
- **P values** of Fig. 6 (item 6) and the small box differences in the PSNR and HS-count panels.

## Open checks

- The authors' code repository (https://github.com/liyuzhu1998/Autopsy-Virtual-Staining, named in the Code availability statement) was not inspected; it should be checked for any script that writes these metrics.
- Whether rows 72-101 are the 30 COVID-19 FOVs: the file has no FOV identifiers, and its row count (70 + 30) is the only link.
- `SD_FIG7.xlsx` (pathologist scores, integers 1-4) was not screened in detail; integer scores on a 1-4 scale cannot be tested meaningfully for a normal stream.

## Technical notes

- Replay constants for the size columns are the roundest values that reproduce every claimed cell at 7 decimals; the screen's own fit for the VS column (345.383396712 + 12.378029475 z, 9 cells) is compatible.

## Status

- Found with `rngdetect` version 0.6.1 (Europe PMC table screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | SD_FIG6.xlsx [Sheet1], column '# of nuclei (HS)', D88:D99 | `matlab:normal`, seed 0, value = `3467.64 + 999.16 * draw` | — | 316–327 | 12 of 12 |
| F1B2 | SD_FIG6.xlsx [Sheet1], column 'Average nuclei size (VS)', E76:E84 | `matlab:normal`, seed 0, value = `345.383396712 + 12.378029475 * draw` | — | 394–402 | 9 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values of MATLAB's `randn` (ziggurat on the Mersenne Twister); the kit reads them from a MATLAB export.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PMC10891155-SD_FIG6.csv` | transcription of `SD_FIG6.xlsx`, Sheet1 (rows 2-101, all six columns) |
| `replay.py` | NumPy-only regeneration of the 95 cells; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | sheet row, column, draw, published, generated (exact) and difference for every cell of rows 72-101 in the five columns |
| `checks.py` | the supporting observations above |
| `make_overlays.py`, `overlays/figure_6_overlay.png`, `figure_comparison.csv` | the Fig. 6 comparison (needs the article PDF in `sources/`) |
| `readme_table.py` | builds the table above from `compare.csv` |
| `screen/` | the CSVs screened with `rngdetect screen` (rows 2-71 and rows 72-101) and its output |
| `requirements.txt` | Python packages |
| `sources/` | downloaded material (article PDF, Source Data zip, arXiv preprint); not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "The authors acknowledge the funding of NSF Biophotonics Program (A.O.) and the NIH National Center for Interventional Biophotonic Technologies (P41 – A.O.)."
