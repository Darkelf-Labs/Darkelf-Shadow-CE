use pyo3::prelude::*;

#[pyfunction]
pub fn video_adblock_script() -> &'static str {
    include_str!("video_adblock.js")
}

#[pyfunction]
pub fn video_adblock_name() -> &'static str {
    "darkelf-original-video-adblock-v1"
}
