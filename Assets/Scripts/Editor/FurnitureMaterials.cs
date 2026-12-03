using UnityEngine;
using UnityEditor;
using System.IO;

public class RepairFurnitureMaterials : EditorWindow
{
    private const string MATERIAL_FOLDER = "Assets/Materials/EscapeProtocol";

    [MenuItem("Tools/Escape Protocol/Aplicar Cores aos Moveis")]
    public static void ApplyFurnitureMaterials()
    {
        EnsureMaterialFolder();

        Material metalDark = CreateMaterial("MAT_EP_Metal_Dark", new Color(0.04f, 0.05f, 0.06f), 0.6f, 0.45f);
        Material metalLight = CreateMaterial("MAT_EP_Metal_Light", new Color(0.55f, 0.58f, 0.60f), 0.8f, 0.30f);
        Material blueDoor = CreateMaterial("MAT_EP_Blue_Door", new Color(0.12f, 0.42f, 0.58f), 0.45f, 0.38f);
        Material lightBlue = CreateMaterial("MAT_EP_Light_Blue", new Color(0.35f, 0.70f, 0.90f), 0.4f, 0.35f);
        Material shelfWood = CreateMaterial("MAT_EP_Shelf_Wood", new Color(0.45f, 0.31f, 0.18f), 0.05f, 0.65f);
        Material mattress = CreateMaterial("MAT_EP_Mattress", new Color(0.08f, 0.09f, 0.13f), 0.0f, 0.85f);
        Material pillow = CreateMaterial("MAT_EP_Pillow", new Color(0.16f, 0.17f, 0.20f), 0.0f, 0.85f);
        Material blanket = CreateMaterial("MAT_EP_Blanket", new Color(0.03f, 0.08f, 0.16f), 0.0f, 0.80f);
        Material boxBlue = CreateMaterial("MAT_EP_Box_Blue", new Color(0.16f, 0.55f, 0.78f), 0.35f, 0.42f);
        Material boxGrey = CreateMaterial("MAT_EP_Box_Grey", new Color(0.28f, 0.30f, 0.34f), 0.5f, 0.4f);
        Material boxOrange = CreateMaterial("MAT_EP_Box_Orange", new Color(0.70f, 0.32f, 0.08f), 0.3f, 0.45f);
        Material cyanLight = CreateEmissionMaterial("MAT_EP_Cyan_Light", new Color(0.0f, 0.85f, 1.0f), 2.5f);
        Material black = CreateMaterial("MAT_EP_Black", new Color(0.01f, 0.012f, 0.015f), 0.4f, 0.55f);
        Material tableTop = CreateMaterial("MAT_EP_Table_Top", new Color(0.08f, 0.10f, 0.13f), 0.65f, 0.38f);
        Material chairSeat = CreateMaterial("MAT_EP_Chair_Seat", new Color(0.04f, 0.06f, 0.10f), 0.1f, 0.75f);

        GameObject[] selectedObjects = Selection.gameObjects;

        if (selectedObjects.Length == 0)
        {
            Debug.LogWarning("Seleciona primeiro os móveis na Hierarchy.");
            return;
        }

        int changed = 0;

        foreach (GameObject root in selectedObjects)
        {
            Renderer[] renderers = root.GetComponentsInChildren<Renderer>(true);

            foreach (Renderer renderer in renderers)
            {
                string objectName = renderer.gameObject.name.ToLower();
                string parentName = root.name.ToLower();

                Material chosenMaterial = metalDark;

                // -----------------------------
                // ARMÁRIOS
                // -----------------------------
                if (objectName.Contains("door") || objectName.Contains("porta"))
                {
                    chosenMaterial = blueDoor;
                }
                else if (objectName.Contains("handle") || objectName.Contains("puxador"))
                {
                    chosenMaterial = metalLight;
                }
                else if (parentName.Contains("armario") || parentName.Contains("armário"))
                {
                    chosenMaterial = metalDark;
                }

                // -----------------------------
                // ESTANTES
                // -----------------------------
                if (parentName.Contains("estante") || objectName.Contains("estante"))
                {
                    if (
                        objectName.Contains("shelf") ||
                        objectName.Contains("board") ||
                        objectName.Contains("prateleira")
                    )
                    {
                        chosenMaterial = shelfWood;
                    }
                    else if (
                        objectName.Contains("post") ||
                        objectName.Contains("beam") ||
                        objectName.Contains("frame") ||
                        objectName.Contains("support")
                    )
                    {
                        chosenMaterial = metalLight;
                    }
                    else if (objectName.Contains("box") || objectName.Contains("caixa"))
                    {
                        chosenMaterial = boxGrey;
                    }
                    else
                    {
                        chosenMaterial = metalLight;
                    }
                }

                // -----------------------------
                // CAIXAS
                // -----------------------------
                if (
                    parentName.Contains("box") ||
                    parentName.Contains("boxes") ||
                    parentName.Contains("caixa") ||
                    objectName.Contains("box") ||
                    objectName.Contains("caixa")
                )
                {
                    if (objectName.Contains("orange") || objectName.Contains("laranja"))
                    {
                        chosenMaterial = boxOrange;
                    }
                    else if (objectName.Contains("grey") || objectName.Contains("cinza"))
                    {
                        chosenMaterial = boxGrey;
                    }
                    else if (
                        objectName.Contains("edge") ||
                        objectName.Contains("borda") ||
                        objectName.Contains("frame")
                    )
                    {
                        chosenMaterial = black;
                    }
                    else
                    {
                        chosenMaterial = boxBlue;
                    }
                }

                // -----------------------------
                // BELICHES / CAMAS
                // -----------------------------
                if (
                    parentName.Contains("beliche") ||
                    parentName.Contains("bunk") ||
                    objectName.Contains("bunk") ||
                    objectName.Contains("bed")
                )
                {
                    if (objectName.Contains("mattress") || objectName.Contains("colchao") || objectName.Contains("colchão"))
                    {
                        chosenMaterial = mattress;
                    }
                    else if (objectName.Contains("pillow") || objectName.Contains("almofada"))
                    {
                        chosenMaterial = pillow;
                    }
                    else if (objectName.Contains("blanket") || objectName.Contains("cobertor"))
                    {
                        chosenMaterial = blanket;
                    }
                    else if (objectName.Contains("light") || objectName.Contains("luz"))
                    {
                        chosenMaterial = cyanLight;
                    }
                    else
                    {
                        chosenMaterial = metalLight;
                    }
                }

                // -----------------------------
                // MESA
                // -----------------------------
                if (parentName.Contains("mesa") || objectName.Contains("mesa") || objectName.Contains("table"))
                {
                    if (objectName.Contains("luz") || objectName.Contains("light"))
                    {
                        chosenMaterial = cyanLight;
                    }
                    else if (objectName.Contains("perna") || objectName.Contains("leg"))
                    {
                        chosenMaterial = metalLight;
                    }
                    else
                    {
                        chosenMaterial = tableTop;
                    }
                }

                // -----------------------------
                // CADEIRAS
                // -----------------------------
                if (parentName.Contains("cadeira") || objectName.Contains("cadeira") || objectName.Contains("chair"))
                {
                    if (
                        objectName.Contains("assento") ||
                        objectName.Contains("seat") ||
                        objectName.Contains("almofada")
                    )
                    {
                        chosenMaterial = chairSeat;
                    }
                    else if (objectName.Contains("light") || objectName.Contains("luz"))
                    {
                        chosenMaterial = cyanLight;
                    }
                    else
                    {
                        chosenMaterial = metalLight;
                    }
                }

                Material[] mats = renderer.sharedMaterials;

                for (int i = 0; i < mats.Length; i++)
                {
                    mats[i] = chosenMaterial;
                }

                renderer.sharedMaterials = mats;
                changed++;
            }
        }

        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();

        Debug.Log("Materiais aplicados com sucesso em " + changed + " objetos.");
    }

    private static void EnsureMaterialFolder()
    {
        if (!AssetDatabase.IsValidFolder("Assets/Materials"))
        {
            AssetDatabase.CreateFolder("Assets", "Materials");
        }

        if (!AssetDatabase.IsValidFolder(MATERIAL_FOLDER))
        {
            AssetDatabase.CreateFolder("Assets/Materials", "EscapeProtocol");
        }
    }

    private static Material CreateMaterial(string name, Color color, float metallic, float smoothness)
    {
        string path = MATERIAL_FOLDER + "/" + name + ".mat";

        Material mat = AssetDatabase.LoadAssetAtPath<Material>(path);

        if (mat == null)
        {
            mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));

            if (mat.shader == null)
            {
                mat = new Material(Shader.Find("Standard"));
            }

            AssetDatabase.CreateAsset(mat, path);
        }

        mat.name = name;
        mat.color = color;

        if (mat.HasProperty("_BaseColor"))
        {
            mat.SetColor("_BaseColor", color);
        }

        if (mat.HasProperty("_Color"))
        {
            mat.SetColor("_Color", color);
        }

        if (mat.HasProperty("_Metallic"))
        {
            mat.SetFloat("_Metallic", metallic);
        }

        if (mat.HasProperty("_Smoothness"))
        {
            mat.SetFloat("_Smoothness", smoothness);
        }

        return mat;
    }

    private static Material CreateEmissionMaterial(string name, Color color, float intensity)
    {
        string path = MATERIAL_FOLDER + "/" + name + ".mat";

        Material mat = AssetDatabase.LoadAssetAtPath<Material>(path);

        if (mat == null)
        {
            mat = new Material(Shader.Find("Universal Render Pipeline/Lit"));

            if (mat.shader == null)
            {
                mat = new Material(Shader.Find("Standard"));
            }

            AssetDatabase.CreateAsset(mat, path);
        }

        mat.name = name;
        mat.color = color;

        if (mat.HasProperty("_BaseColor"))
        {
            mat.SetColor("_BaseColor", color);
        }

        if (mat.HasProperty("_Color"))
        {
            mat.SetColor("_Color", color);
        }

        mat.EnableKeyword("_EMISSION");

        Color emissionColor = color * intensity;

        if (mat.HasProperty("_EmissionColor"))
        {
            mat.SetColor("_EmissionColor", emissionColor);
        }

        return mat;
    }
}