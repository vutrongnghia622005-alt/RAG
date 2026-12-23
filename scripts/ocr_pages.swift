import AppKit
import CryptoKit
import Foundation
import PDFKit
import Vision

// Usage: swift scripts/ocr_pages.swift input.pdf output.jsonl
guard CommandLine.arguments.count == 3 else {
    fputs("Usage: ocr_pages.swift input.pdf output.jsonl\n", stderr)
    exit(2)
}

let source = URL(fileURLWithPath: CommandLine.arguments[1])
let output = URL(fileURLWithPath: CommandLine.arguments[2])
guard let document = PDFDocument(url: source) else {
    fputs("Cannot open PDF: \(source.path)\n", stderr)
    exit(1)
}

var completed = Set<Int>()
if FileManager.default.fileExists(atPath: output.path) {
    for line in try String(contentsOf: output, encoding: .utf8).split(separator: "\n") {
        guard let data = line.data(using: .utf8),
              let record = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let page = record["page_number"] as? Int else {
            fputs("Invalid checkpoint: \(output.path)\n", stderr)
            exit(1)
        }
        if record["error"] == nil, let text = record["text"] as? String, !text.isEmpty {
            completed.insert(page)
        }
    }
} else {
    FileManager.default.createFile(atPath: output.path, contents: nil)
}

let handle = try FileHandle(forWritingTo: output)
try handle.seekToEnd()
defer { try? handle.close() }

for index in 0..<document.pageCount where !completed.contains(index + 1) {
    autoreleasepool {
        let pageNumber = index + 1
        var record: [String: Any] = [
            "page_number": pageNumber, "text": "", "confidence": 0.0,
            "ocr_engine": "Apple Vision", "render_dpi": 250,
            "recognition_languages": ["vi-VT", "en-US"],
            "language_correction": false,
            "os_version": ProcessInfo.processInfo.operatingSystemVersionString,
        ]
        do {
            guard let page = document.page(at: index) else {
                throw NSError(domain: "OCR", code: 1, userInfo: [NSLocalizedDescriptionKey: "Missing PDF page"])
            }
            let bounds = page.bounds(for: .cropBox)
            let scale = 250.0 / 72.0
            let size = NSSize(width: bounds.width * scale, height: bounds.height * scale)
            let thumbnail = page.thumbnail(of: size, for: .cropBox)
            var rect = CGRect(origin: .zero, size: thumbnail.size)
            guard let image = thumbnail.cgImage(forProposedRect: &rect, context: nil, hints: nil) else {
                throw NSError(domain: "OCR", code: 2, userInfo: [NSLocalizedDescriptionKey: "Cannot render PDF page"])
            }
            let request = VNRecognizeTextRequest()
            request.recognitionLevel = .accurate
            request.recognitionLanguages = ["vi-VT", "en-US"]
            request.usesLanguageCorrection = false
            request.usesCPUOnly = true
            record["ocr_revision"] = request.revision
            try VNImageRequestHandler(cgImage: image).perform([request])
            let observations = (request.results ?? []).sorted {
                if abs($0.boundingBox.midY - $1.boundingBox.midY) > 0.01 {
                    return $0.boundingBox.midY > $1.boundingBox.midY
                }
                return $0.boundingBox.minX < $1.boundingBox.minX
            }
            let candidates = observations.compactMap { $0.topCandidates(1).first }
            record["text"] = candidates.map(\.string).joined(separator: "\n")
            record["confidence"] = candidates.isEmpty ? 0.0 :
                Double(candidates.reduce(Float(0)) { $0 + $1.confidence }) / Double(candidates.count)
            let hash = SHA256.hash(data: Data((record["text"] as! String).utf8))
            record["text_sha256"] = hash.map { String(format: "%02x", $0) }.joined()
        } catch {
            record["error"] = error.localizedDescription
        }
        do {
            let data = try JSONSerialization.data(withJSONObject: record, options: [.sortedKeys])
            try handle.write(contentsOf: data + Data([0x0a]))
            try handle.synchronize()
        } catch {
            fputs("Cannot save page \(pageNumber): \(error)\n", stderr)
            exit(1)
        }
        fputs("\(source.lastPathComponent): \(pageNumber)/\(document.pageCount)\n", stderr)
    }
}
