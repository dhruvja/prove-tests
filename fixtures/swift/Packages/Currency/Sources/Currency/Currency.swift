/// Formats a cent amount as a dollar string, for example 1234 -> "$12.34".
public func formatCents(_ cents: Int) -> String {
    let sign = cents < 0 ? "-" : ""
    let value = abs(cents)
    let fraction = value % 100 < 10 ? "0\(value % 100)" : "\(value % 100)"
    return "\(sign)$\(value / 100).\(fraction)"
}
