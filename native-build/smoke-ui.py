# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget
from shadow.native_qt import apply_native_sheet

app = QApplication([])
w = QWidget()
apply_native_sheet(w, 0, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "ca2a90db654f19755584fc0e4bf4d55c0dd464b1c32a8f37befb9ba98e8ab7df"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 1, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "dfc350fe1c6fee8abc89ca5db8a52e2db89b9a86420104b7ae56071c7a7b4f42"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 2, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "4eb5f6b47316b91a77bdf2c887a742b7709151d9398b96182c6fc707fc6b1fa5"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 3, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "5f472bd0da27f6cd58c0d0d7ab3ffa93aeef465678ec51b206e2fab4e9d218ea"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 4, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "0133898cefb685a0bd206f8b945f077534f97a92bc0c7e00c4acd359bf945a6f"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 5, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "c9f24b0dc021e97258d23a884d277a86c2015c5046da9a181d5b999593db5d91"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 6, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "f2195ef22872b734cacdeb43891038a9f7f0bfd507ad9319aa94401ceefcc186"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 7, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "5bb21b4eeb522fd6fdd16e7c3c1081b275abb040e5a1ab55a3d89afe99b241d2"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 8, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "d600145c0d92b1db5cc2b316ae1655e0291060b180bdaf34d957cc78ea49df18"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 9, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "7939b4d60476ed3c45781308e51dcbc6bb80c4d8bffbe0c96201ab366658b8be"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 10, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "5d760da08d68136475cfb36745b531a6ad199009db36eed948da2d30b69634f5"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 11, *["#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "b78a36712d8223fb813dc2331e69b3ec57033e2b18e52a46bc5d908dbbda3901"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 12, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "eca3bf084c8087120571c278843c37002cc31f828768e67f6fe548b5c1823595"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 13, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "e328953da3d8defcf19b12104e84b50aa34ffb1cb3970163f0bcb13eda0f76b7"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 14, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "a3ee8f420dbefbfb26e8436ebe3127555493381a18a4f9a0c8ff1bad8f763b46"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 15, *["#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "26b9701c7faf2036b3ae54c1f2b86bf00e5df85af00b64933dd91088f8936ac1"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 16, *["#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "58464c5d71db967376fff9f6f43d9cda9f0f9971220d019c04c2860a4f1b0733"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 17, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "0c0fe9235a3ab6624c5be573f88046899a72bdf9f45a8d9da73868566f66784a"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 18, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "db4688f65f9ccd6b416934f98c5698f4b1322eb7f4d5385461cf7617d1e7f5b0"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 19, *["#123456", "#123456", "#123456", "#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "0a53736b12f592bb16d571aafdc17512185203d816a3aa99ff11ec3e8a6fb556"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 20, *["#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "97e232efda6c46c0308e5aad06eaa06c6387e9e5bb40f7ab67d3da84fa3f9869"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 21, *["#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "67a7fc548ba8c450a271cf8322f90dfc4a51d51fd3330b6a11d89738d7e7739d"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 22, *["#123456", "#123456", "#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "f59ce7d255c7bec8e4b83e08e66b5885698944143988ec2519a8958ad63910e8"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 23, *["#123456", "#123456", "#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "b58bf260ce6ec0d7668e83aad06b0cbe29360563ea1c9f8b3b5611ec0c536760"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 24, *["#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "c512de063f9f3b92b67cc1d64a7e5799fee2bf1bd547d810fb0c5e4878d83d33"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 25, *["#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "f3e21a9cca2f82ca6076fdc1fb4a66508604d1929785781a096d922e571013d6"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 26, *["#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "f3e21a9cca2f82ca6076fdc1fb4a66508604d1929785781a096d922e571013d6"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(
    w,
    27,
    *[
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
        "#123456",
    ],
)  # noqa: E501
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "851e77cf38bcce1b5be793ddd55dfbc248e0200954a907ac12c1bf5832b93d05"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 28, *["#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "d8ac57cf21673cf13a88e509377f34e732ef10166f55fb751ebaae4d182479bd"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 29, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "78f0d4404fb1b6ead4d9476690269a2e775ded76f9fcf3a13484ae167bb43cb7"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 30, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "35136b98cd0acd57f77b4b88a696c23972d9238a9841499ebea76193e9de9102"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 31, *["#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "d8ac57cf21673cf13a88e509377f34e732ef10166f55fb751ebaae4d182479bd"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 32, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "4c5916f5f396bf18e795cdf2a33e3065c7dc2d0f7972696679d2c51032d082ed"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 33, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "2e4d1be8a8fee423a70e6bd0da5e8c7656c1567c185455fdffdc8d3cbcc17ef6"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 34, *["#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "dc5e1d87c884aee9eb86dd020e7a183daa91d6503988b5f2179bcd54ff80f525"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 35, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "8007ffe3797fcfe33c5ace1f0d5fd83a6bcfbc7df891d5c9178eae839724675d"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 36, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "bc889bd52056b158d363d285566b456fb72e74ef4e556a9028ec8196eb70f57f"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 37, *["#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "536b5a01d6f01f9044808019d49402d08160ac98240fbd8e254b4842be4b66f1"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(
    w,
    38,
    *["#123456", "#123456", "#123456", "#123456", "#123456", "#123456", "#123456", "#123456", "#123456", "#123456", "#123456"],
)  # noqa: E501
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "16b061a855a277f4b7b10e76593d9e8e0a88a4321c5f14032d667f302eabf55e"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 39, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "70a8a4e9c8409f02b27b2254e5c15fc8f97d46339fa36cd28b875dde0f18e471"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 40, *[])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "f899f9c6164a71fb2afdcba8180680f201476d1cbd895782039085e68cb19794"
):
    raise AssertionError()  # noqa: E501
apply_native_sheet(w, 41, *["#123456", "#123456", "#123456", "#123456", "#123456"])
if not (
    hashlib.sha256(w.styleSheet().encode()).hexdigest() == "8e8eb304c0b2157b24db89b1c447841b9c8d3710d815fb326a93501bc2bcefa3"
):
    raise AssertionError()  # noqa: E501
print("Native UI stylesheet parity passed")

from PySide6.QtWidgets import QLabel, QProgressBar, QPushButton  # noqa: E402
from shadow.native_qt import configure_download_row  # noqa: E402

row = QWidget()
label, progress, button = QLabel("test"), QProgressBar(), QPushButton("Cancel")
configure_download_row(row, label, progress, button)
if not (row.layout().count() == 3):
    raise AssertionError()
if not (all((x.parent() == row for x in (label, progress, button)))):
    raise AssertionError()
if not ((progress.minimum(), progress.maximum()) == (0, 100)):
    raise AssertionError()
print("Native download row passed")
