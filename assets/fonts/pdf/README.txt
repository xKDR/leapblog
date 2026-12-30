Fonts that only the article PDFs use (theme/pdf/preamble.tex loads them by
file). The web pages take Spectral, Public Sans and Geist Mono from Google
Fonts and never read this folder. All are under the SIL Open Font License 1.1
(OFL.txt beside this file), which allows them to be kept in a public
repository and embedded in a PDF.

Spectral-Italic.ttf, Spectral-MediumItalic.ttf,
Spectral-SemiBold.ttf, Spectral-SemiBoldItalic.ttf
    Spectral 2.001, Production Type. Copyright 2017 The Spectral Project
    Authors (github.com/productiontype/spectral). Copied from TeX Live 2025
    (the `spectral` package). The upright Regular and Medium are in the
    folder above; these are the cuts it lacked. Italic is the author note
    and emphasis; SemiBold is bold.

PublicSans-Regular.ttf
    Public Sans 2.001 at weight 400. Copyright 2015 The Public Sans Project
    Authors (github.com/uswds/public-sans). Made from ../PublicSans-Variable.ttf
    with fontTools (varLib.instancer, wght=400), the way ../PublicSans-SemiBold.ttf
    was made: LaTeX wants one file for one weight. There is no Public Sans
    italic in the repository; the PDF slants the upright where an italic is
    called for in a caption or a table.

JetBrainsMono-Regular.otf, JetBrainsMono-Italic.otf, JetBrainsMono-Bold.otf
    JetBrains Mono 2.305. Copyright 2020 The JetBrains Mono Project Authors
    (github.com/JetBrains/JetBrainsMono). Copied from TeX Live 2025 (the
    `jetbrainsmono-otf` package). It stands in for Geist Mono, the web
    page's code font, which is not in the repository. Put GeistMono-Regular.ttf
    and GeistMono-Medium.ttf in the folder above and the PDF uses them.
    The Regular is also where the PDF finds a sign that Spectral or Public
    Sans lacks: an arrow, a tick, a Greek letter.

Loretta (title and headings) is licensed, and the licence held is for the
web only: WOFF2 files, which LaTeX cannot read and which the licence does not
allow to be converted. With a desktop licence, put Loretta-Medium.otf,
Loretta-MediumItalic.otf, Loretta-Bold.otf and Loretta-BoldItalic.otf (or
the .ttf) in ../loretta/ and the PDF uses them. Without them it uses Spectral
Medium, the face the web page shows until Loretta has loaded.
