param baseName string
param workspaceId string

resource ai 'Microsoft.Insights/components@2020-02-02' = {
  name: '${baseName}-apii'
  location: 'East Asia'
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: workspaceId
  }
}

output connectionString string = ai.properties.ConnectionString
