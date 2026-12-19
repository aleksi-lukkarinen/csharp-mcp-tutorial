using System.Security.Cryptography;

static class Scan
{
    public const string Question = "Also check net9.0 in the same Atlas cache?";

    public static string Stamp()
    {
        var store = new DirectoryStore(["fixtures"]);
        var hashes = new List<string>();
        foreach (var path in store.List().Where(p => p.StartsWith("fixtures/cache/atlas/",
                     StringComparison.Ordinal)))
        {
            using var file = store.OpenRead(path);
            hashes.Add(path + "=" + Convert.ToHexString(SHA256.HashData(file)));
        }
        return string.Join("|", hashes);
    }

    public static void Advance(Job job, bool pretendChanged)
    {
        if (job.State != "working") return;
        job.Changed = pretendChanged || job.Stamp != Stamp();
        if (!job.Changed)
        {
            var history = new History(new DirectoryStore(["fixtures"]));
            string target = job.Reports.Count == 0 ? job.Framework : "net9.0";
            job.Reports.Add(history.Find("Atlas", target));
            job.Changed = job.Stamp != Stamp();
        }
        bool ask = !job.Changed && job.Reports.Count == 1 && job.Framework == "net10.0";
        job.State = ask ? "input_required" : "completed";
        job.Updated = DateTimeOffset.UtcNow;
    }
}
