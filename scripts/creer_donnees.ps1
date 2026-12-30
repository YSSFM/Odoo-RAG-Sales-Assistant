# Crée des données de démonstration dans Odoo (clients, produits, 16 commandes) via l'API JSON-RPC.
# Usage : powershell -ExecutionPolicy Bypass -File .\scripts\creer_donnees.ps1
$db   = Read-Host "Nom de la base Odoo (ex : maboite)"
$user = Read-Host "E-mail de connexion Odoo"
$key  = Read-Host "Clé API (Mes préférences > Sécurité du compte)"
$url  = "https://$db.odoo.com/jsonrpc"

function Rpc($service, $method, $a) {
  $b = @{jsonrpc="2.0"; method="call"; id=1; params=@{service=$service; method=$method; args=$a}} | ConvertTo-Json -Depth 10
  $r = Invoke-RestMethod -Method Post -Uri $url -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($b))
  if ($r.error) { throw ($r.error.data.message) }
  return $r.result
}
$uid = Rpc "common" "authenticate" @($db,$user,$key,@{})
function Call($model, $method, $a, $kw = @{}) { Rpc "object" "execute_kw" @($db,$uid,$key,$model,$method,$a,$kw) }

# Protection contre les doublons
if ((Call "sale.order" "search_count" @(,@())) -gt 0) { "Des commandes existent déjà : arrêt."; return }

# Clients
$clients = "Atlas Distribution","Café Meknès","Coopérative El Hajeb","Boulangerie Salam","Société Zitoun","Librairie Al Maarif","Hôtel Volubilis","Pharmacie Ifrane"
$cid = @(); foreach ($c in $clients) { $cid += Call "res.partner" "create" @(@{name=$c; is_company=$true}) }

# Produits
$prods = @(@("Huile d'olive 5L",180),@("Miel d'Atlas 1kg",120),@("Couscous 25kg",250),@("Thé vert 500g",60),@("Amandes 1kg",95),@("Dattes Medjool 1kg",110),@("Savon d'Alep",35),@("Argan cosmétique 100ml",150),@("Tapis berbère",1200),@("Caisse de pommes",75))
$pid2 = @(); $prix = @()
foreach ($p in $prods) { $pid2 += Call "product.product" "create" @(@{name=$p[0]; list_price=$p[1]; type="consu"}); $prix += $p[1] }

# Commandes : 8 confirmées, 4 brouillons, 3 envoyées, 1 annulée
$etats = @("sale")*8 + @("draft")*4 + @("sent")*3 + @("cancel")
$i = 0
foreach ($etat in $etats) {
  $lignes = @()
  $nb = Get-Random -Minimum 1 -Maximum 4
  foreach ($k in 1..$nb) {
    $j = Get-Random -Minimum 0 -Maximum $pid2.Count
    $lignes += ,@(0,0,@{product_id=$pid2[$j]; product_uom_qty=(Get-Random -Minimum 1 -Maximum 20); price_unit=$prix[$j]})
  }
  $oid = Call "sale.order" "create" @(@{partner_id=$cid[(Get-Random -Minimum 0 -Maximum $cid.Count)]; order_line=$lignes})
  if ($etat -eq "sale") { Call "sale.order" "action_confirm" @(,@($oid)) | Out-Null }
  elseif ($etat -ne "draft") { Call "sale.order" "write" @(@($oid),@{state=$etat}) | Out-Null }
  Call "sale.order" "write" @(@($oid),@{date_order=(Get-Date).AddDays(-(Get-Random -Minimum 1 -Maximum 60)).ToString("yyyy-MM-dd HH:mm:ss")}) | Out-Null
  $i++
}
"$i commandes créées"

# Valeurs de référence pour les tests
$res = Call "sale.order" "search_read" @(,@()) @{fields=@("name","state","amount_total")}
$res | Group-Object state | ForEach-Object { "{0} : {1} commandes, total {2}" -f $_.Name,$_.Count,(($_.Group | Measure-Object amount_total -Sum).Sum) }
