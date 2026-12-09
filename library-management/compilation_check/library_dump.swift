// Dump every library track as TSV: title, artist, album artist, year,
// media kind (raw), file kind string, has-local-file (1/0), is-video (1/0),
// and the names of the playlists named "MASTER LIST DJ ..." that hold it.
import Foundation
import iTunesLibrary

let library = try ITLibrary(apiVersion: "1.0")
var masterOf: [NSNumber: [String]] = [:]
for pl in library.allPlaylists where pl.name.hasPrefix("MASTER LIST DJ") {
    for item in pl.items { masterOf[item.persistentID, default: []].append(pl.name) }
}
func clean(_ s: String) -> String {
    s.replacingOccurrences(of: "\t", with: " ").replacingOccurrences(of: "\n", with: " ")
}
for item in library.allMediaItems {
    let fields = [
        item.title, item.artist?.name ?? "", item.album.albumArtist ?? "",
        String(item.year), String(item.mediaKind.rawValue), item.kind ?? "",
        item.location == nil ? "0" : "1", item.isVideo ? "1" : "0",
        (masterOf[item.persistentID] ?? []).joined(separator: ";"),
    ]
    print(fields.map(clean).joined(separator: "\t"))
}
