using Microsoft.Data.Sqlite;
using System.Security.Cryptography;
using System.Text.Json;

sealed record Job(string Id, string Framework, string Stamp, DateTimeOffset Created)
{
    public DateTimeOffset Updated { get; set; } = Created;
    public string State { get; set; } = "working";
    public bool Changed { get; set; }
    public List<Series> Reports { get; init; } = [];
    public const int Lifetime = 86_400_000;
    public const int Poll = 100;
}

sealed class Ledger(string owner, int daysAhead = 0)
{
    // One writer for each short lab step. Values are bound separately from SQL.
    public Job Edit(string id, Action<Job>? edit = null, string? framework = null,
        bool interrupt = false)
    {
        using var db = new SqliteConnection("Data Source=TasksLab/jobs.db;Pooling=False");
        db.Open();
        using var transaction = db.BeginTransaction(deferred: false);
        using var sql = db.CreateCommand();
        sql.Transaction = transaction;
        sql.CommandText = """
            CREATE TABLE IF NOT EXISTS jobs (
                owner TEXT, intent TEXT, handle TEXT PRIMARY KEY, body TEXT,
                UNIQUE (owner, intent))
            """;
        sql.ExecuteNonQuery();

        bool create = framework != null;
        sql.Parameters.AddWithValue("$owner", owner);
        sql.Parameters.AddWithValue("$id", id);
        sql.CommandText = "SELECT body FROM jobs WHERE owner=$owner AND " +
            (create ? "intent=$id" : "handle=$id");
        var now = DateTimeOffset.UtcNow.AddDays(daysAhead);
        Job job;
        var saved = sql.ExecuteScalar() as string;
        if (saved != null)
        {
            job = JsonSerializer.Deserialize<Job>(saved)!;
            if (job.Created.AddMilliseconds(Job.Lifetime) <= now ||
                (create && framework != job.Framework))
                throw new ArgumentException();
        }
        else
        {
            if (!create) throw new ArgumentException();
            job = new(RandomNumberGenerator.GetHexString(32), framework!, Scan.Stamp(), now);
        }

        edit?.Invoke(job);
        var json = JsonSerializer.Serialize(job);
        if (saved != json)
        {
            sql.CommandText = saved == null
                ? "INSERT INTO jobs VALUES ($owner, $id, $handle, $body)"
                : "UPDATE jobs SET body=$body WHERE owner=$owner AND handle=$handle";
            sql.Parameters.AddWithValue("$handle", job.Id);
            sql.Parameters.AddWithValue("$body", json);
            if (sql.ExecuteNonQuery() != 1) throw new InvalidDataException();
        }
        if (interrupt) Environment.Exit(17); // Controlled child exit before Commit.
        transaction.Commit();
        return job;
    }
}
