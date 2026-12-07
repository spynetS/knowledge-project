;; -*- lexical-binding: t; -*-

(TeX-add-style-hook
 "project_report_template"
 (lambda ()
   (TeX-add-to-alist 'LaTeX-provided-class-options
                     '(("article" "11pt" "a4paper")))
   (TeX-add-to-alist 'LaTeX-provided-package-options
                     '(("fontenc" "T1") ("inputenc" "utf8") ("lmodern" "") ("geometry" "margin=2.5cm" "headheight=14pt") ("graphicx" "") ("booktabs" "") ("listings" "") ("enumitem" "") ("fancyhdr" "") ("hyperref" "colorlinks=true" "linkcolor=blue" "urlcolor=blue" "citecolor=blue")))
   (add-to-list 'LaTeX-verbatim-environments-local "lstlisting")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "href")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperimage")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperbaseurl")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "nolinkurl")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "url")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "path")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "lstinline")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "path")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "lstinline")
   (TeX-run-style-hooks
    "latex2e"
    "article"
    "art11"
    "fontenc"
    "inputenc"
    "lmodern"
    "geometry"
    "graphicx"
    "booktabs"
    "listings"
    "enumitem"
    "fancyhdr"
    "hyperref")
   (TeX-add-symbols
    '("guidance" 1))
   (LaTeX-add-bibitems
    "your-source"))
 :latex)

