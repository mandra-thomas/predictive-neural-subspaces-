all: slides.pdf slides_notes.pdf speaker_script.pdf

slides.pdf: slides.tex FORCE
	latexmk -pdf slides.tex

slides_notes.pdf: slides_notes.tex slides.tex FORCE
	latexmk -pdf slides_notes.tex

speaker_script.pdf: speaker_script.tex FORCE
	latexmk -pdf speaker_script.tex

# presentation_andra-thomas.pdf is the submitted copy of the talk as presented (23 November; = slides.pdf at tag
# freeze-2026-11-23-post-talk). It is frozen: slides.tex has since gained a post-talk section, so it is no longer
# rebuilt from slides.pdf.

clean:
	latexmk -c slides.tex slides_notes.tex speaker_script.tex

FORCE:

.PHONY: all clean FORCE
