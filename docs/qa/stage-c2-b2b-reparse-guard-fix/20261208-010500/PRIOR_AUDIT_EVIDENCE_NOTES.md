# Prior Audit Evidence Notes

- Prior audit: `docs/qa/stage-c2-b2b-symlink-audit/20261208-001500/` (kept intact).
- Known issue noted by operator: `GIT_AFTER.txt` in the prior audit ZIP may have actual size/hash different from the value declared in that audit manifest. This hotfix does not modify prior evidence.
- Prior real tests confirmed external sentinel (`temporary_external_root/external_sentinel.txt`) remained present and unchanged after test operations. The temporary fixture root was then intentionally torn down by test cleanup (so the sentinel no longer exists after teardown; this is expected because the fixture was deleted).
- Prior cleanup F1 (junction sibling) did **not** place a sentinel file inside real task B; therefore this report must **not** claim "B sentinel lost" for F1 specifically. F1 still proved wrong-target resolution/deletion risk by path/target evidence (`targets` resolved to B twice; `rmtree` deleted B).
