# Original model catalogue

The inventory follows the English and Chinese catalogues at upstream commit `b311aaac319439a0a1e8004b4a64c4222c55f38c`. Names below are historical identifiers. Architecture mappings come from this application's constructors and filename dispatch. Published metadata does not expose the checkpoint tensor schema. The assessment did not access model payloads.

| Historical identifier | Upstream catalogue role | Expected local architecture |
|---|---|---|
| `add_face.pth` | Face-region detector for adding mosaic | BiSeNet, ResNet-18 context path, one output class |
| `add_youknow.pth` | Alternate ROI detector, category unspecified in catalogue | Same BiSeNet schema expected; weight semantics unverified |
| `mosaic_position.pth` | Auxiliary mosaic detector referenced by the original README | Same BiSeNet schema, separate checkpoint and digest in clean mode |
| `clean_face_HD.pth` | Image or per-frame generator | pix2pixHD global generator, RGB, 64 base channels, four downsamplings |
| `clean_youknow_resnet_9blocks.pth` | Image or per-frame generator | pix2pix ResNet, nine blocks, RGB, batch norm and dropout module layout |
| `clean_youknow_video.pth` | Temporal generator | BVDNet, N=2, four residual blocks, five input frames plus one prior output |
| `style_apple2orange.pth`, `style_orange2apple.pth` | Object-domain style transforms | RGB ResNet-9 generator, instance norm, no dropout |
| `style_summer2winter.pth`, `style_winter2summer.pth` | Seasonal style transforms | Same RGB style architecture |
| `style_cezanne.pth`, `style_monet.pth`, `style_ukiyoe.pth`, `style_vangogh.pth` | Artistic style transforms | Same RGB style architecture |

The catalogue lists five mosaic-mode entries and eight style entries. The upstream README separately names the auxiliary mosaic detector. The training guide's `clean_face_video_HD.pth` is a naming example for user-trained checkpoints. Local U-Net-128, U-Net-256 and grayscale edge-style constructor support are code capabilities without corresponding entries in the published catalogue.

Historical distribution references are Google Drive and Baidu Pan. GitHub's v0.4.1, v0.5.0 and v0.5.1 release assets are Windows archives, and the upstream Git tree's model directory has only a placeholder. No archive or linked model payload was opened. [Upstream English catalogue](https://github.com/HypoX64/DeepMosaics/blob/b311aaac319439a0a1e8004b4a64c4222c55f38c/docs/pre-trained_models_introduction.md) · [Chinese catalogue](https://github.com/HypoX64/DeepMosaics/blob/b311aaac319439a0a1e8004b4a64c4222c55f38c/docs/pre-trained_models_introduction_CN.md) · [Upstream README](https://github.com/HypoX64/DeepMosaics/blob/b311aaac319439a0a1e8004b4a64c4222c55f38c/README.md) · [Release metadata](https://api.github.com/repos/HypoX64/DeepMosaics/releases)
