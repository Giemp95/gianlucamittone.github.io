#!/bin/sh
# Builds the four CV variants from this folder (see ../README.md).
#   curriculum.pdf                 full CV, private (contact data) -- git-ignored
#   curriculum_short.pdf           short CV, private                -- git-ignored
#   curriculum_censored.pdf        full CV, public                  -- versioned
#   curriculum_short_censored.pdf  short CV, public                 -- versioned
set -e
cd "$(dirname "$0")"
OPTS="-pdf -interaction=nonstopmode"
latexmk $OPTS curriculum.tex
latexmk $OPTS -jobname=curriculum_short -pretex='\def\shortcv{}' -usepretex curriculum.tex
latexmk $OPTS -jobname=curriculum_censored -pretex='\def\censored{}' -usepretex curriculum.tex
latexmk $OPTS -jobname=curriculum_short_censored -pretex='\def\censored{}\def\shortcv{}' -usepretex curriculum.tex
