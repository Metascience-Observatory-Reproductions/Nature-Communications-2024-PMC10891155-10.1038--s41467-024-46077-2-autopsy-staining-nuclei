% Regenerate cells of the Fig. 6 Source Data file (SD_FIG6.xlsx, Sheet1) of Li et al.,
% "Virtual histological staining of unlabeled autopsy tissue", Nature Communications 15: 1684 (2024),
% https://doi.org/10.1038/s41467-024-46077-2, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
%   rng(0);  z = randn(630, 1);     sheet row r = 72..101 takes z(first + r - 71) (1-based)
%   '# of nuclei (VS)'          round(3264.3571428571427 + 888.9970091033024 * z(211:240))
%   'SSIM'                      0.8192772756428571 + 0.041823274794515905 * z(261:290)
%   '# of nuclei (HS)'          round(3467.614285714286 + 999.117774503683 * z(301:330))
%   'Average nuclei size (VS)'  345.383396714 + 12.378029466 * z(391:420)
%   'Average nuclei size (HS)'  348.17350014 + 22.94414985 * z(601:630)
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 630;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
fprintf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

D = dlmread('PMC10891155-SD_FIG6.csv', ',', 1, 0);   % sheet_row, SSIM, PSNR, nuclei VS, nuclei HS, size VS, size HS
sheetrow = D(:, 1);

% each block: data column of D, first draw (1-based, for sheet row 72), a, b, rule (1 = round, 2 = 15 digits, 3 = 7 decimals)
names = {'# of nuclei (VS)', 'SSIM', '# of nuclei (HS)', 'Average nuclei size (VS)', 'Average nuclei size (HS)'};
col   = [4, 2, 5, 6, 7];
first = [211, 261, 301, 391, 601];
a     = [3264.3571428571427, 0.8192772756428571, 3467.614285714286, 345.383396714, 348.17350014];
b     = [888.9970091033024, 0.041823274794515905, 999.117774503683, 12.378029466, 22.94414985];
rule  = [1, 2, 1, 3, 3];

% reproduced cells: sheet rows (draw = first + row - 72), except '# of nuclei (VS)', which lists its draws
rows = { [73 74 77 79 82 86 87 88 89 91 92 96 97 98 99], ...
         [72 73 75:80 82 86 90:97 99 100 101], ...
         [72 73 75 76 77 79 80 82 85 88:99 101], ...
         [73 76:84 88:93 95:98 100 101], ...
         [72 74 75 77:80 82 84 86 88 90 96 98 101] };
drawsVS = [210 212 215 217 220 224 213 214 226 229 231 234 235 232 238] + 1;   % 1-based

n_ok = 0; n_all = 0;
for k = 1:5
  rr = rows{k};
  if k == 1
    dd = drawsVS;
  else
    dd = first(k) + rr - 72;
  end
  ok = 0;
  for i = 1:numel(rr)
    pub = D(sheetrow == rr(i), col(k));
    gen = a(k) + b(k) * z(dd(i));
    if rule(k) == 1
      ok = ok + (pub == round(gen));
    elseif rule(k) == 2
      ok = ok + (abs(pub - gen) <= 5e-15);
    else
      ok = ok + (abs(pub - gen) <= 5e-8);
    end
  end
  fprintf('%s: %d of %d reproduced\n', names{k}, ok, numel(rr));
  n_ok = n_ok + ok; n_all = n_all + numel(rr);
end
fprintf('\n%d of %d claimed cells reproduced.\n', n_ok, n_all);
