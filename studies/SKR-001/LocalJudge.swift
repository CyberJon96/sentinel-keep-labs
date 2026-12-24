// One fresh, on-device session per decision. No tools, file access beyond the input,
// or cloud fallback. The parent process captures stdout as newline-delimited JSON.
import Foundation
import FoundationModels

struct Trial: Decodable {
    let trial: Int
    let instructions: String
    let prompt: String
    let maxTokens: Int
}
struct Result: Encodable {
    let trial: Int
    let model_variant: String
    let raw: String
    let error: String?
    let started: String
    let elapsed_ms: Int
}
func warn(_ message: String) {
    FileHandle.standardError.write(Data((message + "\n").utf8))
}
let model = SystemLanguageModel.default
guard model.isAvailable else {
    warn("On-device model unavailable: \(model.availability)")
    exit(1)
}
guard CommandLine.arguments.count == 2 else {
    warn("Usage: LocalJudge trials.json")
    exit(2)
}
let input = URL(fileURLWithPath: CommandLine.arguments[1])
let encoder = JSONEncoder()
encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
let stamp = ISO8601DateFormatter()
do {
    let jobs = try JSONDecoder().decode([Trial].self, from: Data(contentsOf: input))
    var failures = 0
    for job in jobs {
        let start = Date()
        let clock = DispatchTime.now().uptimeNanoseconds
        let session = LanguageModelSession(model: model, instructions: job.instructions)
        let options = GenerationOptions(samplingMode: .greedy, maximumResponseTokens: job.maxTokens)
        var answer = ""
        var problem: String?
        do {
            let response = try await session.respond(to: job.prompt, options: options)
            answer = response.content
            failures = 0
        } catch {
            problem = error.localizedDescription
            warn("Trial \(job.trial): \(error.localizedDescription)")
            failures += 1
        }
        let duration = (DispatchTime.now().uptimeNanoseconds - clock) / 1_000_000
        let row = Result(trial: job.trial, model_variant: model.variant.displayName, raw: answer, error: problem,
                         started: stamp.string(from: start), elapsed_ms: Int(duration))
        var data = try encoder.encode(row)
        data.append(10)
        FileHandle.standardOutput.write(data)
        if failures == 3 {
            warn("Stopped after three consecutive service errors. Do not score an incomplete run.")
            exit(3)
        }
        if job.trial % 24 == 0 { warn("Finished \(job.trial) of \(jobs.count)") }
    }
} catch {
    warn("Failed to process trials: \(error)")
    exit(1)
}
