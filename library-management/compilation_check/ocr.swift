// OCR every .jpg in a directory with the macOS Vision framework.
// Prints one JSON line per image: {"f": file, "r": [{"t": text, "c": confidence,
// "x","y","w","h": normalized bounding box, origin bottom-left}]}
import Foundation
import ImageIO
import Vision

let dir = URL(fileURLWithPath: CommandLine.arguments[1])
let files = try FileManager.default
    .contentsOfDirectory(at: dir, includingPropertiesForKeys: nil)
    .filter { $0.pathExtension == "jpg" }
    .sorted { $0.lastPathComponent < $1.lastPathComponent }

for f in files {
    guard let src = CGImageSourceCreateWithURL(f as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false  // titles and names are not dictionary text
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    var results: [[String: Any]] = []
    for obs in req.results ?? [] {
        guard let cand = obs.topCandidates(1).first else { continue }
        let b = obs.boundingBox
        results.append([
            "t": cand.string, "c": Double(cand.confidence),
            "x": Double(b.origin.x), "y": Double(b.origin.y),
            "w": Double(b.size.width), "h": Double(b.size.height),
        ])
    }
    let data = try JSONSerialization.data(withJSONObject: ["f": f.lastPathComponent, "r": results])
    print(String(data: data, encoding: .utf8)!)
    fflush(stdout)
}
