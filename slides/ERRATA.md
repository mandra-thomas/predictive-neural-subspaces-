# Errata for the presented slides (recorded 2026-12-03)

The talk as presented is `presentation_andra-thomas.pdf` (frozen) and `slides.tex` at tag
`freeze-2026-11-23-post-talk`; `speaker_script.tex` is unchanged. The presented slides are left unchanged as a record
of what was shown. On 4 December 2026 a post-talk section on the follow-ups A21 and A22 was added to `slides.tex`
after "Takeaways" (before the backup slides); it is not part of the presented talk, and its numbers come from
`RESULTS.md`. The corrections below come from later analyses (A17, A19) and from an AI-agent audit
of 3 December 2026 that recomputed every number from the result files. None of them changes a registered result.
Where `RESULTS.md` or `report/main.tex` differ from the slides, those documents are current.

| Location | Slide says | Correction |
|---|---|---|
| `slides.tex:443`, `:735` | Full-population prior reference 0.159 (mouse mean); the 0.5 s subspace "captures about a third", PCA 8%, 30 s none | A19 showed the 0.159 reference is driven by one session (`4d8c7767`, SWC_038); without it the mouse mean is 0.101, and the session median is 0.108. The capture ratios are ratios of differences between strongly negative raw scores and are withdrawn as not robust (`RESULTS.md`, A16 and A19 sections). |
| `slides.tex:589` (speaker note) | "a persistent prior would be predictable at any of these horizons" | A17 measured the prior's memory at about 12 trials (67 s per bin); only about 59% of its variance is predictable 30 s ahead and about 1% at 2 min. The prior is not persistent on these horizons. |
| `slides.tex:852` | Follow-ups "each pre-registered" | A12 was pre-registered; A13 to A15 were prospectively documented (design committed before the data were analysed, but after the 20 November analysis freeze). |
| `slides.tex:890` | Conservative coupling coefficient negative (−1.43) | −1.43 is the median over mice; the coefficient is negative in 15 of 16 sessions (positive in DY_014). |
| `slides.tex:901`; `speaker_script.tex:500–503` | Burst attenuation presented as the reason for the negative amplitude–rate coupling | The isolated-spike check (bursts removed) is still negative, so burst attenuation does not explain the sign; the sign is unexplained. |
| `slides.tex:910`, `:921` | Mean absolute correlation with own probe-motion trace 0.74; pupil 0.35 | These are session means; the mouse means are 0.73 and 0.34. |
| `slides.tex:555` | The two areas' slow modes "share no fluctuations beyond the ramp" | The test found no sharing above the cross-session null (corrected 0.006, p = 0.48, 12 mice), with limited power; "no detectable sharing" is the supported statement. |
| (not on the slides) | — | The 16 sessions use only 5 distinct IBL pre-generated stimulus sequences, so for the prior the 13 mice are not independent replicates. |
| `speaker_script.tex:468` | "0.159: 0.5 s captures about a third, PCA 8%, 30 s none" | Withdrawn, as for `slides.tex:443` above. |
| (power, if quoted) | — | Later work (A20, and the 3 December audit) puts the registered P2 test below 80% power even for a rise of 0.20. |
