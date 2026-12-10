//! The file sidebar: folder listings, the places to start from (home,
//! drives), and the fonts installed for the font setting.

use serde::Serialize;
use std::path::{Path, PathBuf};

#[derive(Serialize, Debug, PartialEq)]
pub struct Entry {
    pub name: String,
    pub path: String,
    pub dir: bool,
    pub hidden: bool,
    pub size: u64,
    /// Seconds since 1970, 0 when unknown.
    pub modified: u64,
}

#[cfg(windows)]
fn is_hidden(name: &str, meta: &std::fs::Metadata) -> bool {
    use std::os::windows::fs::MetadataExt;
    const HIDDEN: u32 = 0x2;
    const SYSTEM: u32 = 0x4;
    name.starts_with('.') || meta.file_attributes() & (HIDDEN | SYSTEM) != 0
}

#[cfg(not(windows))]
fn is_hidden(name: &str, _meta: &std::fs::Metadata) -> bool {
    name.starts_with('.')
}

/// The folder's entries, folders first, then by name (case ignored).
pub fn list(dir: &Path, show_hidden: bool) -> Result<Vec<Entry>, String> {
    let read = std::fs::read_dir(dir).map_err(|e| e.to_string())?;
    let mut out: Vec<Entry> = read
        .filter_map(|e| e.ok())
        .filter_map(|e| {
            let name = e.file_name().to_string_lossy().to_string();
            let path = e.path();
            // Follows links, so a link to a folder opens like a folder.
            let meta = std::fs::metadata(&path).or_else(|_| e.metadata()).ok()?;
            let hidden = is_hidden(&name, &meta);
            if hidden && !show_hidden {
                return None;
            }
            let modified = meta
                .modified()
                .ok()
                .and_then(|t| t.duration_since(std::time::UNIX_EPOCH).ok())
                .map(|d| d.as_secs())
                .unwrap_or(0);
            Some(Entry { name, path: path.to_string_lossy().to_string(), dir: meta.is_dir(), hidden, size: if meta.is_dir() { 0 } else { meta.len() }, modified })
        })
        .collect();
    out.sort_by(|a, b| b.dir.cmp(&a.dir).then_with(|| a.name.to_lowercase().cmp(&b.name.to_lowercase())));
    Ok(out)
}

#[derive(Serialize)]
pub struct Place {
    pub name: String,
    pub path: String,
}

/// Home, Desktop, Documents, Downloads and the drives (or `/` elsewhere).
pub fn places() -> Vec<Place> {
    let mut out = Vec::new();
    let mut add = |name: &str, p: Option<PathBuf>| {
        if let Some(p) = p.filter(|p| p.is_dir()) {
            out.push(Place { name: name.into(), path: p.to_string_lossy().to_string() });
        }
    };
    add("家目錄", dirs::home_dir());
    add("桌面", dirs::desktop_dir());
    add("文件", dirs::document_dir());
    add("下載", dirs::download_dir());
    if cfg!(windows) {
        for letter in b'A'..=b'Z' {
            let root = format!("{}:\\", letter as char);
            if Path::new(&root).is_dir() {
                out.push(Place { name: format!("本機磁碟 ({}:)", letter as char), path: root });
            }
        }
    } else {
        out.push(Place { name: "/".into(), path: "/".into() });
    }
    out
}

/// The parent folder, for the sidebar's "up" button.
pub fn parent(dir: &str) -> Option<String> {
    Path::new(dir).parent().map(|p| p.to_string_lossy().to_string())
}

#[derive(Serialize, Debug)]
pub struct Font {
    pub family: String,
    pub mono: bool,
}

/// The font families installed, each once, monospaced ones marked.
pub fn fonts() -> Vec<Font> {
    let mut db = fontdb::Database::new();
    db.load_system_fonts();
    let mut map = std::collections::BTreeMap::<String, bool>::new();
    for face in db.faces() {
        // The family name in English (or the first one given).
        if let Some((name, _)) = face.families.first() {
            if name.starts_with('.') || name.is_empty() {
                continue;
            }
            *map.entry(name.clone()).or_default() |= face.monospaced;
        }
    }
    map.into_iter().map(|(family, mono)| Font { family, mono }).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn lists_folders_first_and_hides_dot_files() {
        let dir = std::env::temp_dir().join(format!("rterm-list-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(dir.join("Zeta")).unwrap();
        std::fs::write(dir.join("alpha.txt"), "hello").unwrap();
        std::fs::write(dir.join(".secret"), "").unwrap();
        let names = |v: Vec<Entry>| v.into_iter().map(|e| e.name).collect::<Vec<_>>();
        assert_eq!(names(list(&dir, false).unwrap()), ["Zeta", "alpha.txt"]);
        assert_eq!(names(list(&dir, true).unwrap()), ["Zeta", ".secret", "alpha.txt"]);
        let file = list(&dir, false).unwrap().pop().unwrap();
        assert_eq!((file.dir, file.size), (false, 5));
        assert!(file.modified > 0);
        assert!(list(&dir.join("missing"), false).is_err());
        std::fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn places_and_parent() {
        assert!(!places().is_empty());
        let tmp = std::env::temp_dir().join("x");
        assert_eq!(parent(&tmp.to_string_lossy()), Some(std::env::temp_dir().to_string_lossy().trim_end_matches(std::path::MAIN_SEPARATOR).to_string()));
    }
}
