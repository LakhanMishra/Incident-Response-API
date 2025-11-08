param baseName string
resource la 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: '${baseName}-law'
  location: resourceGroup().location
  properties: { retentionInDays: 30 }
}
output workspaceId string = la.id
