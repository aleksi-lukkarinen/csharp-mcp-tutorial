using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;

namespace Inspection;

public sealed record ApiDeclaration(string DeclaringType, string Name, string Signature);

// PEReader reads metadata from the supplied stream without executing the assembly.
public static class AssemblyMetadata
{
    public static AssemblyIdentity ReadIdentity(Stream assembly)
    {
        using var pe = new PEReader(assembly, PEStreamOptions.LeaveOpen);
        MetadataReader metadata = GetAssemblyMetadata(pe);
        AssemblyDefinition definition = metadata.GetAssemblyDefinition();
        string? framework = null;

        foreach (CustomAttributeHandle handle in definition.GetCustomAttributes())
        {
            CustomAttribute attribute = metadata.GetCustomAttribute(handle);
            if (attribute.Constructor.Kind == HandleKind.MemberReference &&
                metadata.GetMemberReference((MemberReferenceHandle)attribute.Constructor).Parent is
                    { Kind: HandleKind.TypeReference } parent)
            {
                TypeReference type = metadata.GetTypeReference((TypeReferenceHandle)parent);
                if (metadata.StringComparer.Equals(type.Name, "TargetFrameworkAttribute") &&
                    metadata.StringComparer.Equals(type.Namespace, "System.Runtime.Versioning"))
                {
                    BlobReader value = metadata.GetBlobReader(attribute.Value);
                    if (value.ReadUInt16() == 1)
                    {
                        framework = value.ReadSerializedString();
                        break;
                    }
                }
            }
        }

        return new(metadata.GetString(definition.Name), definition.Version.ToString(), framework);
    }

    public static IReadOnlyList<ApiDeclaration> Search(Stream assembly, string nameContains)
    {
        ArgumentNullException.ThrowIfNull(assembly);
        ArgumentNullException.ThrowIfNull(nameContains);

        using var pe = new PEReader(assembly, PEStreamOptions.LeaveOpen);
        MetadataReader metadata = GetAssemblyMetadata(pe);

        var declarations = new List<ApiDeclaration>();
        foreach (TypeDefinitionHandle handle in metadata.TypeDefinitions)
        {
            if (!IsPublic(metadata, handle))
            {
                continue;
            }

            TypeDefinition type = metadata.GetTypeDefinition(handle);
            string typeName = TypeNames.DefinitionName(metadata, handle);
            string simpleName = metadata.GetString(type.Name);
            if (simpleName.Contains(nameContains, StringComparison.OrdinalIgnoreCase))
            {
                declarations.Add(new(typeName, simpleName, typeName));
            }

            foreach (MethodDefinitionHandle methodHandle in type.GetMethods())
            {
                MethodDefinition method = metadata.GetMethodDefinition(methodHandle);
                string methodName = metadata.GetString(method.Name);
                if ((method.Attributes & MethodAttributes.MemberAccessMask) != MethodAttributes.Public ||
                    !methodName.Contains(nameContains, StringComparison.OrdinalIgnoreCase))
                {
                    continue;
                }

                MethodSignature<string> signature = method.DecodeSignature(TypeNames.Instance, genericContext: null);
                var parameterNames = method.GetParameters().Select(metadata.GetParameter)
                    .Where(parameter => parameter.SequenceNumber != 0)
                    .ToDictionary(parameter => (int)parameter.SequenceNumber, parameter => metadata.GetString(parameter.Name));
                var parameters = signature.ParameterTypes.Select((parameterType, index) =>
                    parameterNames.TryGetValue(index + 1, out string? name) && name.Length > 0
                        ? $"{parameterType} {name}"
                        : parameterType);
                var genericNames = method.GetGenericParameters().Select(parameter =>
                    metadata.GetString(metadata.GetGenericParameter(parameter).Name));
                string genericParameters = signature.GenericParameterCount == 0
                    ? ""
                    : $"<{string.Join(", ", genericNames)}>";
                declarations.Add(new(typeName, methodName,
                    $"{signature.ReturnType} {methodName}{genericParameters}({string.Join(", ", parameters)})"));
            }
        }

        return declarations.OrderBy(item => item.DeclaringType, StringComparer.Ordinal)
            .ThenBy(item => item.Signature, StringComparer.Ordinal)
            .ToArray();
    }

    private static MetadataReader GetAssemblyMetadata(PEReader pe)
    {
        if (!pe.HasMetadata)
        {
            throw new BadImageFormatException("The selected file contains no .NET metadata.");
        }

        MetadataReader metadata = pe.GetMetadataReader();
        if (!metadata.IsAssembly)
        {
            throw new BadImageFormatException("The selected file is not a .NET assembly.");
        }

        return metadata;
    }

    private static bool IsPublic(MetadataReader metadata, TypeDefinitionHandle handle)
    {
        TypeDefinition type = metadata.GetTypeDefinition(handle);
        return (type.Attributes & TypeAttributes.VisibilityMask) switch
        {
            TypeAttributes.Public => !type.IsNested,
            TypeAttributes.NestedPublic => !type.GetDeclaringType().IsNil && IsPublic(metadata, type.GetDeclaringType()),
            _ => false
        };
    }
}
