# BaileyOS-Public

## 81 Canon app

The installable reader lives at `/canon/app/`. It is an independent English edition of the 81-book canon of the Ethiopian Orthodox Tewahedo Church. It is not affiliated with, published by, or endorsed by that church.

Privacy page: `/canon/app/privacy.html`

The GitHub Pages workflow publishes the repository root, so the app files under `canon/app/` are included with the rest of the site.

## Store steps still ahead

The web app is a static bundle. It can later be wrapped for the stores, for example with Capacitor.

Google Play:
1. Wrap the static app, with all texts inside the package.
2. Use a release signing key that stays out of this repository.
3. Publish the privacy page URL on the store listing.
4. Complete the Play content rating and data safety forms from what the app actually does: no account, no ads, no tracking, data stays on the device.
5. Decide the United Kingdom rights question for the King James text before a worldwide listing. Rights in the Authorized Version in the United Kingdom are vested in the Crown and administered by Cambridge University Press.

Apple App Store:
1. A Mac, an Apple Developer account, and an iOS wrapper are required.
2. Use the same privacy page URL.
3. Complete App Store privacy answers from the same facts as the privacy page.
4. Resolve the same King James rights question before release in the United Kingdom.

Do not merge or deploy until the owner approves the release.
