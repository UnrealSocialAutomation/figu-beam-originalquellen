# Project website

The GitHub Pages source is [website/](../website/index.html). It contains six static HTML pages, a shared stylesheet, the app icon and a small browser-side script for downloading quote drafts. No build or package installation is required. All local links are relative so the site can be hosted at the repository URL prefix.

## Local preview

From the repository root, run:

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory website
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Open **Library**, try **Use this source**, enter a page and a test quotation, and download the draft. The draft is plain text for editorial review. The workflow operator transfers the approved quote to the local workbook. Visit Workflow and TikTok in the main navigation and open both legal pages from the footer.

The header logo, homepage artwork and browser favicon use the same [1024 × 1024 PNG](../website/assets/app-icon.png), an exact copy of `assets/background_quadratisch.png` from the linked automation repository. The artwork contains the FIGU peace symbol. FIGU Canada distributes related symbol artwork for sharing, but permission for this exact graphic as website branding and as a TikTok app icon has not been verified. Confirm those uses before deploying or uploading it to TikTok. [FIGU Canada’s peace symbol downloads](https://ca.figu.org/peace-symbol-downloads.html)

## Publish on GitHub Pages

1. Complete and legally review the Privacy Policy and Terms of Service drafts. Confirm the operator’s identity and contact information, effective dates and the actual data-handling and applicable legal terms described on those pages. Confirm rights for the branding image.
2. Check the publishing source in **Settings → Pages** for the public archive repository. The website lives in `website/`. The existing `pages/` catalog directory and the automation project remain separate. Verify signed-out access to the site and to any automation documentation linked for reviewers.
3. Commit and push only the reviewed site files, this guide and `.github/workflows/pages.yml` to `main`. Under **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**. See [GitHub’s setup guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
4. Open **Actions → Publish project website → Run workflow** and select `main`. This is a manual deployment. Repeat it when ready to publish updates. Only `website/` is uploaded as a Pages artifact.
5. Open the URL reported by the successful deployment in a signed-out browser. The expected default is [https://unrealsocialautomation.github.io/figu-beam-originalquellen/](https://unrealsocialautomation.github.io/figu-beam-originalquellen/). Check both legal links, the public repository links and the browser favicon.

## TikTok Basic Info and review

- Website URL: the deployed site root.
- Privacy Policy and Terms of Service URLs: `privacy.html` and `terms.html` respectively, under the deployed site root.
- App icon: use `website/assets/app-icon.png` unchanged. Confirm that the name shown in Basic Info matches the website branding.
- If TikTok requires URL ownership verification, follow the [Developer Portal instructions](https://developers.tiktok.com/docs/en/getting-started-create-an-app#verify-url-ownership). For URL-prefix verification, publish the signature file at the location TikTok specifies and re-run the Pages workflow.
- Check the actual integration against the [App Review Guidelines](https://developers.tiktok.com/docs/en/app-review-guidelines) and [Content Sharing Guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines). The current implementation requests two scopes for which the documented Direct Post flow has no separate operation: `user.info.basic` and `video.upload`. Confirm the necessary scopes, the creator-facing preview, setting selection and consent, the intended audience, and the sandbox demonstration before submission. The Pages site is documentation and the local workflow is where the demo must show the integration.

## Editorial provenance

The [source notes](../website/sources.html) draw on these files in this repository:

- `documents/figu-reading-samples/leseprobe_figu_kelch_der_wahrheit-goblet_of_the_truth.pdf`. Printed p. 5, ch. 1 §§1, 4 and 7, and ch. 2 §1. The exact sample’s reuse permission remains to be confirmed.
- `documents/gratisschriften/die_lehre-kelch_der_wahrheit-und_allgemein_geisteslehre.pdf`. PDF pp. 1–3, including the copyright statement and printed p. 1. The essay names CC BY-NC-ND 2.5 CH. The site links to the publisher’s index and FIGU Australia’s accessible version.
- `CONTENT-LICENSE.md` and `docs/source-notes.md` informed the rights check and attribution. They describe the need to verify rights individually.
- `catalog/documents.csv` supplied the original links for `und_es_sei_frieden_auf_erden.pdf`, `aphorismen_gedanken_und_sinnsprueche.pdf` and `macht_der_gedanken.pdf`. The library also links to the [public source archive](https://github.com/UnrealSocialAutomation/figu-beam-originalquellen) and its full document catalog.

The library publishes original summaries and links to the publisher. Before adding any reproductions or publishing generated videos, check the exact edition, quotation or adaptation rights, translations and synthetic narration, music and backgrounds.
