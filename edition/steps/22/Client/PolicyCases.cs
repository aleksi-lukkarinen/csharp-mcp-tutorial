// Fictional outcomes of prior validation, with no passwords, tokens or endpoints.
public static class PolicyCases
{
    public static string Decide(string issuer, string audience, bool allowed, bool forward)
    {
        if (issuer != "training") return "stop before redemption";
        if (audience != "reports") return "wrong audience";
        if (!allowed) return "insufficient scope";
        if (forward) return "no passthrough";
        return "read allowed";
    }

    public static int Run()
    {
        string[] results = [
            Decide("other", "reports", true, false), Decide("training", "other", true, false),
            Decide("training", "reports", false, false), Decide("training", "reports", true, true),
            Decide("training", "reports", true, false)
        ];
        Console.WriteLine(string.Join(" | ", results));
        return results is ["stop before redemption", "wrong audience", "insufficient scope",
                           "no passthrough", "read allowed"] ? 0 : 1;
    }
}
