public sealed class NoteService(string? supplied)
{
    public const string Setting = "ATLAS_TRAINING_NOTE";

    public string Lookup() => supplied switch
    {
        null => "missing",
        "sample-accepted" => "accepted: compare both declarations",
        _ => "rejected"
    };
}
