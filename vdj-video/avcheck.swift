// Check that Apple's media stack (AVFoundation: Music, QuickTime) plays a file:
// both tracks recognised and playable, and the whole audio track decodes.
// Prints one JSON object. Usage: swift vdj-video/avcheck.swift FILE
import AVFoundation
import Foundation

func fourCC(_ code: FourCharCode) -> String {
    let bytes = [24, 16, 8, 0].map { UInt8((code >> $0) & 255) }
    return String(bytes: bytes, encoding: .macOSRoman) ?? "?"
}

let asset = AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))
let done = DispatchSemaphore(value: 0)
var report: [String: Any] = [:]

Task {
    do {
        report["playable"] = try await asset.load(.isPlayable)
        report["duration"] = try await asset.load(.duration).seconds
        var tracks: [[String: Any]] = []
        for track in try await asset.load(.tracks) {
            let formats = try await track.load(.formatDescriptions)
            let range = try await track.load(.timeRange)
            tracks.append([
                "type": track.mediaType.rawValue,
                "codec": formats.map { fourCC(CMFormatDescriptionGetMediaSubType($0)) }.joined(separator: ","),
                "start": range.start.seconds,
                "duration": range.duration.seconds,
                "playable": try await track.load(.isPlayable),
            ])
        }
        report["tracks"] = tracks
        if let audio = try await asset.loadTracks(withMediaType: .audio).first {
            let reader = try AVAssetReader(asset: asset)
            let output = AVAssetReaderTrackOutput(track: audio, outputSettings: [
                AVFormatIDKey: kAudioFormatLinearPCM, AVLinearPCMBitDepthKey: 32,
                AVLinearPCMIsFloatKey: true, AVLinearPCMIsBigEndianKey: false,
                AVLinearPCMIsNonInterleaved: false,
            ])
            reader.add(output)
            reader.startReading()
            var frames = 0
            var rate = 0.0
            while let buffer = output.copyNextSampleBuffer() {
                frames += CMSampleBufferGetNumSamples(buffer)
                if rate == 0, let fmt = CMSampleBufferGetFormatDescription(buffer),
                   let asbd = CMAudioFormatDescriptionGetStreamBasicDescription(fmt) {
                    rate = asbd.pointee.mSampleRate
                }
            }
            report["audio_decoded_seconds"] = rate > 0 ? Double(frames) / rate : 0
            report["audio_decode_ok"] = reader.status == .completed
        }
    } catch {
        report["error"] = "\(error)"
    }
    done.signal()
}
done.wait()
let data = try! JSONSerialization.data(withJSONObject: report, options: [.sortedKeys])
print(String(data: data, encoding: .utf8)!)
