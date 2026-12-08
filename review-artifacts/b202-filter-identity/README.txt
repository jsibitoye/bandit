Bandit B202 filter-identity review

This reproduces the classification results for PyCQA/bandit PR1451 at c2756bd218f15c5dd6a9ab231fa80dada8035f56, compared with base 3b5e651fd657a0251d44c9ea86f18c429246cf2c. The source fixtures are scanned, never executed. No archive is opened or extracted.

In an isolated Bandit checkout and Python environment, install Bandit from that checkout with `python -m pip install -e .`. Save probe.py in a directory outside the checkout. Run `python probe.py PATH_TO_CHECKOUT head` on the reviewed head, then switch the isolated checkout to the pinned base and run `python probe.py PATH_TO_CHECKOUT base`. The script writes the 14 fixture files and full local result JSON beside itself. It invokes Bandit's actual B202 CLI once for each fixture.

results.json contains the observed findings and exit codes from Python 3.11.9 on Windows. Full local stderr and machine-specific paths are omitted from that portable summary. The method-members case triggers an internal AttributeError on the base; the head reports LOW instead. The three same-name/attribute cases report HIGH on the base and no finding on the head. The renamed genuine safe filter retains a LOW warning on the head, while its unrenamed equivalent is suppressed.

The existing B202 functional test passes on the head. The broader functional file returned 77 passes and two failures on both revisions: test_baseline_filter and test_multiline_code. This is not a clean whole-project test run.
