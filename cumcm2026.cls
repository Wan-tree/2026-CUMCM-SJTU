\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{cumcm2026}[2026/08/30 v2.1 TEXPage-safe CUMCM 2026 electronic-paper class]

% Electronic submission class: the PDF starts directly with the abstract page.
\LoadClass[UTF8,a4paper,12pt,fontset=none]{ctexart}

\RequirePackage{fontspec}
\RequirePackage{geometry}
\RequirePackage{amsmath,amssymb,mathtools,bm}
\RequirePackage{booktabs,array,tabularx,longtable,multirow}
\RequirePackage{graphicx,float,caption,subcaption}
\RequirePackage{enumitem}
\RequirePackage{xcolor}
\RequirePackage{listings}
\RequirePackage{xeCJK-listings}
\RequirePackage{siunitx}
\RequirePackage{microtype}
\RequirePackage{titlesec}
\RequirePackage{fancyhdr}
\RequirePackage{hyperref}
\RequirePackage{cleveref}
\RequirePackage{xurl}
\RequirePackage{etoolbox}

% ---------- Page geometry: national 2026 minimum is 2.5 cm on every side ----------
\geometry{a4paper,left=2.5cm,right=2.5cm,top=2.5cm,bottom=2.5cm,headheight=14pt,footskip=1.2cm}

% ---------- Portable academic fonts (TeX Live only; stable on TEXPage) ----------
% TeX Gyre Termes gives Latin text a restrained Times-like academic character.
% Font files are bundled with TeX Live, so output remains reproducible online.
\setmainfont{texgyretermes-regular.otf}[
  BoldFont=texgyretermes-bold.otf,
  ItalicFont=texgyretermes-italic.otf,
  BoldItalicFont=texgyretermes-bolditalic.otf
]
\setsansfont{lmsans10-regular.otf}[
  BoldFont=lmsans10-bold.otf,
  ItalicFont=lmsans10-oblique.otf,
  BoldItalicFont=lmsans10-boldoblique.otf
]
\setmonofont{lmmono10-regular.otf}[
  BoldFont=lmmonolt10-bold.otf,
  ItalicFont=lmmono10-italic.otf,
  BoldItalicFont=lmmonolt10-boldoblique.otf
]
% The AR PL TrueType CJK fonts carry a usable Unicode map in the generated PDF.
% Unlike Fandol's CID/CFF embedding, they render reliably in PDF.js/PDFium-based
% in-app previews as well as Acrobat, Preview and Poppler.
\setCJKmainfont{gbsn00lp.ttf}[
  FakeBold=0.55,
  BoldFont=gbsn00lp.ttf,
  BoldFeatures={FakeBold=4}
]
\setCJKsansfont{gbsn00lp.ttf}[AutoFakeBold=4]
\newCJKfontfamily\cumcmkai{gkai00mp.ttf}[AutoFakeBold=3]
\setCJKmonofont{gbsn00lp.ttf}[AutoFakeBold=3]

% ---------- Body typography ----------
\AtBeginDocument{\fontsize{12pt}{14.4pt}\selectfont\setcounter{page}{1}}
\setlength{\parindent}{2em}
\setlength{\parskip}{0pt}
\linespread{1.28}
\setlength{\emergencystretch}{2em}
\allowdisplaybreaks[2]
\setlength{\abovedisplayskip}{8.5pt plus 2pt minus 2pt}
\setlength{\belowdisplayskip}{8.5pt plus 2pt minus 2pt}
\setlist{leftmargin=2em,labelsep=0.6em,itemsep=0.16em,topsep=0.38em,parsep=0pt}

% ---------- Page numbers ----------
\pagestyle{fancy}
\fancyhf{}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\thepage}\renewcommand{\headrulewidth}{0pt}\renewcommand{\footrulewidth}{0pt}}

% ---------- Headings ----------
\renewcommand{\thesection}{\arabic{section}}
\renewcommand{\thesubsection}{\arabic{section}.\arabic{subsection}}
\renewcommand{\thesubsubsection}{\arabic{section}.\arabic{subsection}.\arabic{subsubsection}}
% Chinese academic convention: clearly weighted headings over a Song-style body.
% Size and spacing stay restrained so the hierarchy is visible but not blocky.
\titleformat{\section}{\centering\rmfamily\fontsize{17pt}{20.4pt}\selectfont\bfseries}{\thesection}{0.65em}{}
\titleformat{\subsection}{\rmfamily\fontsize{13.5pt}{16.2pt}\selectfont\bfseries}{\thesubsection}{0.65em}{}
\titleformat{\subsubsection}{\rmfamily\fontsize{12pt}{14.4pt}\selectfont\bfseries}{\thesubsubsection}{0.65em}{}
\titlespacing{\section}{0pt}{1.48em}{0.86em}
\titlespacing{\subsection}{0pt}{0.90em}{0.40em}
% Give the smallest heading a little more breathing room before the body text.
\titlespacing{\subsubsection}{0pt}{0.82em}{0.56em}

% ---------- Title + abstract page ----------
\makeatletter
\renewcommand{\maketitle}{%
  \thispagestyle{plain}%
  \begin{center}
    {\sffamily\fontsize{20pt}{24pt}\selectfont\bfseries\@title\par}
  \end{center}
  \vspace{0.80em}%
}
\AtBeginDocument{\hypersetup{pdftitle={\@title},pdfauthor={},pdfsubject={2026 CUMCM参赛论文}}}
\makeatother

\renewenvironment{abstract}{%
  \begin{center}{\sffamily\zihao{3}\bfseries 摘\quad 要}\end{center}
  \vspace{0.05em}\fontsize{12pt}{14.4pt}\selectfont%
}{%
  \par\clearpage
}
\newcommand{\keywords}[1]{\par\vspace{0.72em}\noindent{\sffamily\bfseries 关键词：}#1}

% ---------- Figures and tables ----------
\graphicspath{{figs/}}
\DeclareGraphicsExtensions{.pdf,.png,.jpg,.jpeg}
\captionsetup{font={footnotesize,rm},labelfont=bf,labelsep=quad,skip=6pt}
\captionsetup[table]{position=top}
\renewcommand{\figurename}{图}
\renewcommand{\tablename}{表}
\renewcommand{\arraystretch}{1.0}
\newcolumntype{Y}{>{\centering\arraybackslash}X}
\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\newcolumntype{R}{>{\raggedleft\arraybackslash}X}

% ---------- Hyperlinks and references ----------
\hypersetup{unicode=true,hidelinks,pdfauthor={},bookmarksnumbered=true,bookmarksopen=false}
\urlstyle{same}
\renewcommand{\refname}{参考文献}
% Excellent CUMCM papers commonly keep references as the final numbered body section.
\makeatletter
\patchcmd{\thebibliography}{\section*{\refname}}{\section{\refname}}{}{}
\makeatother
\crefname{figure}{图}{图}
\crefname{table}{表}{表}
\crefformat{equation}{#2式~(#1)#3}

% ---------- Exact 2026 AI declaration wording ----------
\newcommand{\CumcmAINotUsed}{%
  \section*{AI工具使用声明}
  本参赛队在竞赛过程中未使用任何AI工具。
}
\newcommand{\CumcmAIUsed}[1]{%
  \section*{AI工具使用声明}
  本参赛队在竞赛过程中使用了AI工具，主要用于#1，详细使用情况见支撑材料。
}

% ---------- Support-file list ----------
\newcommand{\SupportFile}[2]{\item \nolinkurl{#1}：#2}

% ---------- Appendix ----------
\newcommand{\CumcmAppendix}{%
  \clearpage
  \phantomsection\label{cumcm:appendix-start}%
  \appendix
  \renewcommand{\thesection}{\Alph{section}}
  \renewcommand{\thesubsection}{\Alph{section}.\arabic{subsection}}
  \renewcommand{\thesubsubsection}{\Alph{section}.\arabic{subsection}.\arabic{subsubsection}}
  \titleformat{\section}{\centering\sffamily\zihao{3}\bfseries}{附录\thesection}{0.65em}{}
}

% ---------- Long code listings ----------
\definecolor{codegray}{HTML}{555555}
\lstdefinestyle{cumcmappendixcode}{
  basicstyle=\ttfamily\fontsize{8.2pt}{9.8pt}\selectfont,
  numbers=left,
  numberstyle=\fontsize{6.8pt}{8pt}\selectfont\color{codegray},
  stepnumber=1,
  numbersep=8pt,
  frame=single,
  rulecolor=\color{black!25},
  backgroundcolor=\color{white},
  keywordstyle=\bfseries,
  commentstyle=\color{codegray},
  stringstyle=\color{black},
  breaklines=true,
  breakatwhitespace=false,
  showstringspaces=false,
  columns=fullflexible,
  keepspaces=true,
  xleftmargin=2.2em,
  framexleftmargin=1.6em,
  aboveskip=0.65em,
  belowskip=0.85em,
  captionpos=t
}
\renewcommand{\lstlistingname}{代码}
\lstset{style=cumcmappendixcode}
\sisetup{detect-all,group-minimum-digits=4}

\endinput
