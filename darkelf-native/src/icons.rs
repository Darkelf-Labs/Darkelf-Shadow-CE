// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use std::fmt::Write;

fn geometry(name: &str, color: &str, size: u32) -> Option<String> {
    let s = f64::from(size);
    let unit = 100.0 / s;
    let integer = |v: f64| v.floor() * unit;
    let mut body = String::new();
    let mut width = 1.8_f64.max(s * 0.10) * unit;
    let rect = |x: f64, y: f64, w: f64, h: f64, r: f64| {
        format!(r#"<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>"#)
    };
    let circle = |x: f64, y: f64, r: f64| format!(r#"<circle cx="{x}" cy="{y}" r="{r}"/>"#);
    let path = |d: &str| format!(r#"<path d="{d}"/>"#);
    let arc = |cx: f64, cy: f64, rx: f64, ry: f64, start: f64, span: f64| {
        let a = -start.to_radians();
        let b = -(start + span).to_radians();
        let (x, y) = (cx + rx * a.cos(), cy + ry * a.sin());
        let (u, v) = (cx + rx * b.cos(), cy + ry * b.sin());
        let large = u8::from(span > 180.0);
        format!(r#"<path d="M{x} {y} A{rx} {ry} 0 {large} 0 {u} {v}"/>"#)
    };
    match name {
        "dot" => {
            return Some(format!(
                r#"<circle cx="50" cy="50" r="{}" fill="{color}"/>"#,
                (50.0 - 4.0 * unit).max(0.0)
            ));
        }
        "left" | "right" => {
            width = 2.5_f64.max(s * 0.12) * unit;
            body = path(if name == "left" {
                "M66 18 L36 50 L66 82"
            } else {
                "M34 18 L64 50 L34 82"
            });
        }
        "shield" => {
            return Some(format!(
                r#"<path fill="{color}" d="M50 5 L10 25 L10 55 C10 75 30 90 50 95 C70 90 90 75 90 55 L90 25 Z"/>"#
            ));
        }
        "reload" => {
            width = 2.2_f64.max(s * 0.10) * unit;
            body = arc(50., 50., 32., 32., 45., 290.);
            let t = (-335_f64).to_radians();
            let (x, y) = (50. + 32. * t.cos(), 50. + 32. * t.sin());
            let (tx, ty) = (t.sin(), -t.cos());
            let (a, b) = (x - tx * 22. + ty * 8., y - ty * 22. - tx * 8.);
            let (c, d) = (x - tx * 22. - ty * 8., y - ty * 22. + tx * 8.);
            write!(
                body,
                r#"<path d="M{x} {y} L{a} {b} L{c} {d} Z" fill="{color}" stroke="none"/>"#
            )
            .ok()?;
        }
        "inspector" => {
            width = 2.0_f64.max((s * 0.085).floor()) * unit;
            for r in [38., 18.] {
                let x = r * 0.866;
                let h = r * 0.5;
                body += &path(&format!(
                    "M50 {} L{} {} L{} {} L50 {} L{} {} L{} {} Z",
                    50. - r,
                    50. + x,
                    50. - h,
                    50. + x,
                    50. + h,
                    50. + r,
                    50. - x,
                    50. + h,
                    50. - x,
                    50. - h
                ));
            }
        }
        "cut" => {
            width = 2.0_f64.max(s * 0.10) * unit;
            body = circle(30., 34., 12.)
                + &circle(30., 66., 12.)
                + &path("M30 34 L47 50 L82 78 M30 66 L47 50 L82 22");
        }
        "copy" => {
            body = rect(18., 18., 44., 52., 2. * unit) + &rect(36., 34., 44., 52., 2. * unit);
        }
        "paste" => {
            body = rect(22., 22., 56., 60., 2. * unit)
                + &rect(36., 10., 28., 16., 2. * unit)
                + &path(&format!(
                    "M{} {} H{} M{} {} H{}",
                    integer(s * 0.34),
                    integer(s * 0.42),
                    integer(s * 0.66),
                    integer(s * 0.34),
                    integer(s * 0.56),
                    integer(s * 0.60)
                ));
        }
        "delete" => {
            body = rect(28., 30., 44., 48., 0.)
                + &path(&format!(
                    "M{} {} H{} M{} {} H{} M{} {} V{} M{} {} V{}",
                    integer(s * 0.22),
                    integer(s * 0.30),
                    integer(s * 0.78),
                    integer(s * 0.40),
                    integer(s * 0.22),
                    integer(s * 0.60),
                    integer(s * 0.42),
                    integer(s * 0.40),
                    integer(s * 0.68),
                    integer(s * 0.58),
                    integer(s * 0.40),
                    integer(s * 0.68)
                ));
        }
        "select_all" => {
            body = rect(18., 18., 64., 64., 2. * unit) + &path("M30 52 L44 66 L72 34");
        }
        "bookmark" | "bookmark_filled" => {
            width = 2.0_f64.max((s / 10.).floor()) * unit;
            body = path("M28 14 H72 V88 L50 68 L28 88 Z");
            if name == "bookmark_filled" {
                body = format!(r#"<g fill="{color}">{body}</g>"#);
                if s * 0.44 > 4. {
                    body += &format!(
                        r#"<g fill="white" fill-opacity="0.17647" stroke="none">{}</g>"#,
                        rect(
                            28. + 2. * unit,
                            14. + 2. * unit,
                            44. - 4. * unit,
                            14.,
                            2. * unit
                        )
                    );
                }
            }
        }
        "find" => {
            width = 2.0_f64.max((s / 10.).floor()) * unit;
            body = circle(37.5, 37.5, 22.5) + &path("M52 52 L82 82");
        }
        "source" => {
            width = 1.5_f64.max(s / 10.) * unit;
            body = path(&format!(
                "M{} {} L{} {} L{} {} M{} {} L{} {} L{} {}",
                integer(s * 0.42),
                integer(s * 0.24),
                integer(s * 0.20),
                integer(s * 0.50),
                integer(s * 0.42),
                integer(s * 0.76),
                integer(s * 0.58),
                integer(s * 0.24),
                integer(s * 0.80),
                integer(s * 0.50),
                integer(s * 0.58),
                integer(s * 0.76)
            ));
        }
        "keyboard" => {
            width = 2.0_f64.max((s / 10.).floor()) * unit;
            body = rect(12., 22., 76., 56., 3. * unit);
            for row in 0..2 {
                for col in 0..5 {
                    body += &rect(
                        22. + 14. * f64::from(col),
                        34. + 14. * f64::from(row),
                        9.,
                        9.,
                        1.5 * unit,
                    );
                }
            }
            body += &rect(30., 58., 40., 9., 1.5 * unit);
        }
        "java" => {
            width = (s * 0.08).floor().max(1.) * unit;
            for i in 0..3 {
                let x = 35. + 15. * f64::from(i);
                let y = 16. + 5. * f64::from(i);
                body += &path(&format!(
                    "M{x} {y} C{} {} {} {} {x} {}",
                    x + 8.,
                    y + 4.,
                    x - 8.,
                    y + 10.,
                    y + 18.
                ));
            }
            body += &arc(50., 64.5, 30., 11.5, 0., 180.);
            body += &arc(50., 72., 22., 9., 0., 180.);
            body += &arc(50., 85., 33., 7., 0., 180.);
            body += &arc(77., 73., 9., 11., 40., 175.);
        }
        "settings" => {
            width = 1.8_f64.max(s * 0.09) * unit;
            for i in 0..8 {
                let a = f64::from(i) * std::f64::consts::PI / 4.;
                body += &path(&format!(
                    "M{} {} L{} {}",
                    50. + 28. * a.cos(),
                    50. + 28. * a.sin(),
                    50. + 37. * a.cos(),
                    50. + 37. * a.sin()
                ));
            }
            body += &circle(50., 50., 28.);
            body += &circle(50., 50., 16.);
        }
        "nuke" => {
            let w = 2.0_f64.max((s * 0.08).floor()) * unit;
            body = format!(
                r##"<circle cx="50" cy="50" r="42" fill="{color}" stroke="#111412" stroke-width="{w}"/><g fill="#111412" stroke="none"><circle cx="50" cy="50" r="12"/>"##
            );
            for i in 0..3 {
                write!(body,r#"<path transform="translate(50 50) rotate({})" d="M-11 -14.4 L11 -14.4 L6.05 -30 L-6.05 -30 Z"/>"#,i*120).ok()?;
            }
            body += "</g>";
            return Some(body);
        }
        _ => return None,
    }
    Some(format!(
        r#"<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{body}</g>"#
    ))
}

#[pyfunction]
pub fn native_icon_svg(name: &str, color: &str, size: u32) -> PyResult<String> {
    if !(1..=256).contains(&size)
        || color.len() != 7
        || !color.starts_with('#')
        || !color.as_bytes()[1..].iter().all(u8::is_ascii_hexdigit)
    {
        return Err(PyValueError::new_err("invalid icon size or RGB color"));
    }
    let body =
        geometry(name, color, size).ok_or_else(|| PyValueError::new_err("unknown native icon"))?;
    Ok(format!(
        r#"<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 100 100">{body}</svg>"#
    ))
}

#[cfg(test)]
mod tests {
    use super::geometry;
    #[test]
    fn all_icons() {
        for name in [
            "dot",
            "left",
            "right",
            "shield",
            "reload",
            "inspector",
            "cut",
            "copy",
            "paste",
            "delete",
            "select_all",
            "bookmark",
            "bookmark_filled",
            "find",
            "source",
            "keyboard",
            "java",
            "settings",
            "nuke",
        ] {
            assert!(!geometry(name, "#A855F7", 22).unwrap().is_empty());
        }
        assert!(geometry("unknown", "#A855F7", 22).is_none());
    }
}
