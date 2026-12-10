// Dump the unique tracks of the DJ playlists as TSV, for coverage_audit.py.
//
// Columns: persistent ID (hex), playlists holding it (";"-joined), excluded (1/0),
// title, artist, year, genre, BPM, comments, has-local-file (1/0), DRM (1/0),
// date added (yyyy-MM-dd).
//
// Reads the library database through Apple's iTunesLibrary framework: seconds for
// the whole library, where AppleScript costs one Apple Event per field. A track
// listed several times in a playlist (Music's repeated-entries bug) prints once.
//
// Usage: swift coverage_audit.swift EXCLUSIONS_PLAYLIST DJ_PLAYLIST [DJ_PLAYLIST ...]

import Foundation
import iTunesLibrary

func fail(_ message: String) -> Never {
    FileHandle.standardError.write((message + "\n").data(using: .utf8)!)
    exit(1)
}

let args = Array(CommandLine.arguments.dropFirst())
guard args.count >= 2 else {
    FileHandle.standardError.write("usage: coverage_audit.swift EXCLUSIONS_PLAYLIST DJ_PLAYLIST ...\n".data(using: .utf8)!)
    exit(2)
}
let exclusionsName = args[0]
let djNames = Array(args.dropFirst())

let library: ITLibrary
do {
    library = try ITLibrary(apiVersion: "1.0")
} catch {
    fail("cannot open library: \(error)")
}

// A name must match exactly one playlist: a second playlist of the same name
// (in another folder) would otherwise be picked or skipped silently.
func playlist(named name: String) -> ITLibPlaylist {
    let matches = library.allPlaylists.filter { $0.name == name }
    if matches.count != 1 { fail("expected 1 playlist named \"\(name)\", found \(matches.count)") }
    return matches[0]
}

let excluded = Set(playlist(named: exclusionsName).items.map { $0.persistentID })
var order: [NSNumber] = []
var items: [NSNumber: ITLibMediaItem] = [:]
var memberOf: [NSNumber: [String]] = [:]
for name in djNames {
    for item in playlist(named: name).items {
        let id = item.persistentID
        if items[id] == nil { items[id] = item; order.append(id) }
        if !(memberOf[id] ?? []).contains(name) { memberOf[id, default: []].append(name) }
    }
}

let day = DateFormatter()
day.locale = Locale(identifier: "en_US_POSIX")
day.dateFormat = "yyyy-MM-dd"

func clean(_ s: String) -> String {
    s.replacingOccurrences(of: "\t", with: " ")
        .replacingOccurrences(of: "\n", with: " ")
        .replacingOccurrences(of: "\r", with: " ")
}

for id in order {
    let item = items[id]!
    let fields = [
        String(format: "%016llX", id.uint64Value),
        (memberOf[id] ?? []).joined(separator: ";"),
        excluded.contains(id) ? "1" : "0",
        item.title,
        item.artist?.name ?? "",
        String(item.year),
        item.genre,
        String(item.beatsPerMinute),
        item.comments ?? "",
        item.location == nil ? "0" : "1",
        item.isDRMProtected ? "1" : "0",
        item.addedDate.map { day.string(from: $0) } ?? "",
    ]
    print(fields.map(clean).joined(separator: "\t"))
}
