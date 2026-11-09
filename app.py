"""Application Streamlit de consultation, autonome, sans accès SQL ni annotations."""
from pathlib import Path
from decimal import Decimal
import json
import html
from zipfile import ZipFile
import pandas as pd
import streamlit as st

SNOWFLAKE_SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 750" role="img" aria-label="Modèle dimensionnel en flocon ComparateurBI"><rect width="1160" height="750" rx="20" fill="#f5f8f6"/><path d="M310 140 H340 V300 H380" fill="none" stroke="#71998b" stroke-width="3"/><path d="M545 190 V270" fill="none" stroke="#71998b" stroke-width="3"/><path d="M800 110 H710" fill="none" stroke="#71998b" stroke-width="3"/><path d="M830 345 H710" fill="none" stroke="#71998b" stroke-width="3"/><path d="M310 410 H380" fill="none" stroke="#71998b" stroke-width="3"/><path d="M545 580 V480" fill="none" stroke="#71998b" stroke-width="3"/><text x="326" y="132" font-family="Arial" font-size="13" fill="#355e50">1 → N</text><text x="554" y="237" font-family="Arial" font-size="13" fill="#355e50">1 → N</text><text x="738" y="99" font-family="Arial" font-size="13" fill="#355e50">1 → N</text><text x="744" y="335" font-family="Arial" font-size="13" fill="#355e50">1 → N</text><text x="318" y="399" font-family="Arial" font-size="13" fill="#355e50">1 → N</text><text x="554" y="537" font-family="Arial" font-size="13" fill="#355e50">1 → N</text><rect x="380" y="270" width="330" height="210" rx="12" fill="white" stroke="#a5c2b6"/><path d="M392 270 H698 Q710 270 710 282 V312 H380 V282 Q380 270 392 270" fill="#125f50"/><text x="394" y="297" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.FACT_PRIX_ACHAT</text><text x="394" y="336" fill="#28463c" font-family="Arial" font-size="13">PK  fact_prix_achat_id</text><text x="394" y="360" fill="#28463c" font-family="Arial" font-size="13">FK  date_key · produit_key</text><text x="394" y="384" fill="#28463c" font-family="Arial" font-size="13">FK  enseigne_key · client_key · localite_key</text><text x="394" y="408" fill="#28463c" font-family="Arial" font-size="13">type_operation · prix_observe</text><text x="394" y="432" fill="#28463c" font-family="Arial" font-size="13">prix_normal · est_promotion</text><text x="394" y="456" fill="#28463c" font-family="Arial" font-size="13">batch_id · source_file · source_row_id</text><rect x="30" y="70" width="280" height="140" rx="12" fill="white" stroke="#a5c2b6"/><path d="M42 70 H298 Q310 70 310 82 V112 H30 V82 Q30 70 42 70" fill="#26483d"/><text x="44" y="97" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.DIM_DATE</text><text x="44" y="136" fill="#28463c" font-family="Arial" font-size="13">PK  date_key</text><text x="44" y="160" fill="#28463c" font-family="Arial" font-size="13">date_complete · jour · mois</text><text x="44" y="184" fill="#28463c" font-family="Arial" font-size="13">trimestre · annee</text><rect x="380" y="30" width="330" height="160" rx="12" fill="white" stroke="#a5c2b6"/><path d="M392 30 H698 Q710 30 710 42 V72 H380 V42 Q380 30 392 30" fill="#26483d"/><text x="394" y="57" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.DIM_PRODUIT</text><text x="394" y="96" fill="#28463c" font-family="Arial" font-size="13">PK  produit_key</text><text x="394" y="120" fill="#28463c" font-family="Arial" font-size="13">FK  categorie_key</text><text x="394" y="144" fill="#28463c" font-family="Arial" font-size="13">nom_produit_reference · marque</text><text x="394" y="168" fill="#28463c" font-family="Arial" font-size="13">taille · unite</text><rect x="800" y="40" width="330" height="140" rx="12" fill="white" stroke="#a5c2b6"/><path d="M812 40 H1118 Q1130 40 1130 52 V82 H800 V52 Q800 40 812 40" fill="#26483d"/><text x="814" y="67" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.DIM_CATEGORIE_PRODUIT</text><text x="814" y="106" fill="#28463c" font-family="Arial" font-size="13">PK  categorie_key</text><text x="814" y="130" fill="#28463c" font-family="Arial" font-size="13">id_categorie_source</text><text x="814" y="154" fill="#28463c" font-family="Arial" font-size="13">categorie_produit</text><rect x="830" y="280" width="280" height="130" rx="12" fill="white" stroke="#a5c2b6"/><path d="M842 280 H1098 Q1110 280 1110 292 V322 H830 V292 Q830 280 842 280" fill="#26483d"/><text x="844" y="307" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.DIM_ENSEIGNE</text><text x="844" y="346" fill="#28463c" font-family="Arial" font-size="13">PK  enseigne_key</text><text x="844" y="370" fill="#28463c" font-family="Arial" font-size="13">nom_enseigne</text><rect x="30" y="350" width="280" height="130" rx="12" fill="white" stroke="#a5c2b6"/><path d="M42 350 H298 Q310 350 310 362 V392 H30 V362 Q30 350 42 350" fill="#26483d"/><text x="44" y="377" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.DIM_CLIENT</text><text x="44" y="416" fill="#28463c" font-family="Arial" font-size="13">PK  client_key</text><text x="44" y="440" fill="#28463c" font-family="Arial" font-size="13">client_id_source</text><rect x="380" y="580" width="330" height="140" rx="12" fill="white" stroke="#a5c2b6"/><path d="M392 580 H698 Q710 580 710 592 V622 H380 V592 Q380 580 392 580" fill="#26483d"/><text x="394" y="607" fill="white" font-family="Arial" font-size="16" font-weight="700">dw.DIM_LOCALITE</text><text x="394" y="646" fill="#28463c" font-family="Arial" font-size="13">PK  localite_key</text><text x="394" y="670" fill="#28463c" font-family="Arial" font-size="13">delegation · localite</text><text x="394" y="694" fill="#28463c" font-family="Arial" font-size="13">code_postal</text></svg>'

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='Repère · Ghofrane Toukebri',page_icon='🛒',layout='wide')

def read_asset(name):
    with ZipFile(ROOT/'snapshot.zip') as archive:
        return archive.read(name)

@st.cache_data
def snapshot():
    data=json.loads(read_asset('data/dashboard.json'))
    plan=json.loads(read_asset('data/annotation-plan.json'))
    return data,plan

def money(value):
    if value is None:return 'Indisponible'
    return f'{Decimal(str(value)):.3f}'.replace('.',',')+' TND'

data,plan=snapshot()
products=pd.DataFrame(data['produits'])
pairs=pd.DataFrame(data['candidats'])
st.markdown("""
<style>
.block-container {max-width:1440px;padding-top:2.3rem;padding-bottom:3rem;}
[data-testid="stSidebar"] {border-right:1px solid rgba(128,128,128,.18);}
h1,h2,h3 {letter-spacing:-.035em;}
[data-testid="stMetric"] {border:1px solid rgba(128,128,128,.22);border-radius:16px;padding:20px 22px;background:rgba(128,128,128,.045);}
[data-testid="stMetricValue"] {font-weight:650;letter-spacing:-.035em;}
[data-testid="stDataFrame"] {border-radius:12px;overflow:hidden;}
[data-testid="stAlert"] {border-radius:12px;}
.rep-hero {background:linear-gradient(120deg,#103b34,#12675a);border-radius:22px;padding:34px 38px;color:#fff;margin-bottom:24px;}
.rep-eyebrow {text-transform:uppercase;letter-spacing:.18em;font-size:11px;font-weight:700;color:#b8e3c9;}
.rep-hero h1 {font-size:clamp(28px,3vw,44px);color:#fff;margin:10px 0 4px;padding:0;}
.rep-hero p {color:#d9e9e0;margin:0;font-size:14px;}
.rep-pill {display:inline-block;border:1px solid #80b1a2;border-radius:30px;padding:5px 12px;margin-top:18px;font-size:12px;color:#e7f5eb;}
.rep-card {border:1px solid rgba(128,128,128,.24);border-radius:16px;padding:20px;margin-bottom:12px;min-height:140px;}
.rep-brand {font-size:12px;text-transform:uppercase;letter-spacing:.12em;color:#46a591;font-weight:700;}
.rep-card h4 {margin:8px 0;font-size:17px;}
.rep-card p {font-size:13px;opacity:.75;}
.rep-price {font-size:25px;font-weight:700;color:#46a591;}
.rep-footer {margin-top:40px;padding-top:18px;border-top:1px solid rgba(128,128,128,.2);font-size:12px;opacity:.65;}
</style>
<div class="rep-hero"><div class="rep-eyebrow">REPÈRE · Observatoire des prix</div>
<h1>Carrefour × Géant</h1><p>Comprendre le catalogue. Examiner les équivalences. Comparer après validation.</p>
<span class="rep-pill">Collecte · 11–12 janvier 2025</span> <span class="rep-pill">Prix en TND</span></div>
""",unsafe_allow_html=True)
st.sidebar.markdown('## REPÈRE')
st.sidebar.caption('COMPARATEUR DE PRIX · BI')
section=st.sidebar.radio('Explorer',['Synthèse','Catalogue','Promotions','Rapprochement','Comparaisons validées','Qualité et traçabilité','Power BI','Méthodes et limites'])
st.sidebar.divider()
st.sidebar.markdown('**Ghofrane Toukebri**')
st.sidebar.caption('Consultation uniquement · instantané du 9 novembre 2026. Aucun label personnel publié.')
with st.sidebar.expander('À propos des données'):
    st.write('Aucune connexion au SQL Server local. Le reclassement Crèmerie et ses 35 règles sont une projection locale ; migration SQL en attente.')
st.subheader(section)


def family_chart(frame):
    chart=frame.groupby(['famille','enseigne']).size().reset_index(name='Observations')
    st.vega_lite_chart(chart,{
        'mark':{'type':'bar','cornerRadiusEnd':4},
        'encoding':{
            'y':{'field':'famille','type':'nominal','sort':'-x','title':None},
            'x':{'field':'Observations','type':'quantitative','title':'Observations'},
            'color':{'field':'enseigne','type':'nominal','scale':{'domain':['Carrefour','Géant'],'range':['#16a085','#deb16a']},'legend':{'title':None,'orient':'top'}},
            'tooltip':[{'field':'famille'},{'field':'enseigne'},{'field':'Observations','type':'quantitative'}]},
        'height':270},width='stretch')

families=['Toutes']+sorted(products['famille'].unique())

if section=='Synthèse':
    st.caption('Vue d’ensemble de la collecte · les prix reflètent des conditionnements différents.')
    selected=st.selectbox('Explorer une famille',families)
    p=products if selected=='Toutes' else products[products.famille==selected]
    cols=st.columns(4)
    cols[0].metric('Observations',f'{len(p):,}'.replace(',',' '))
    cols[1].metric('Promotions',int(p.est_promotion.sum()))
    cols[2].metric('Produits comparables validés',0)
    cols[3].metric('Couverture validée','0,00 %')
    if len(p):
        lo,hi=st.columns(2)
        lo.metric('Prix minimum',money(min(map(Decimal,p.prix))))
        hi.metric('Prix maximum',money(max(map(Decimal,p.prix))))
        a,b=st.columns(2)
        with a:
            st.subheader('Composition du catalogue');family_chart(p)
        with b:
            st.subheader('Répartition des enseignes')
            counts=p.groupby('enseigne').size()
            for store,count in counts.items():
                st.markdown(f'**{store}** · {count:,} observations · {count/len(p):.1%}'.replace(',', ' '))
                st.progress(int(count)*100//len(p))
            st.info('Les comparaisons de prix nécessitent des équivalences validées. Le volume du catalogue ne mesure pas la compétitivité.')
    st.caption('Les extrêmes portent sur un catalogue hétérogène, pas sur deux offres d’un même produit.')

elif section=='Catalogue':
    a,b,c=st.columns(3)
    family=a.selectbox('Famille',families)
    store=b.selectbox('Enseigne',['Toutes','Carrefour','Géant'])
    query=c.text_input('Rechercher un produit ou une marque')
    p=products.copy()
    if family!='Toutes':p=p[p.famille==family]
    if store!='Toutes':p=p[p.enseigne==store]
    if query:p=p[(p.libelle.fillna('')+' '+p.marque.fillna('')).str.contains(query,case=False,regex=False)]
    st.caption(f'{len(p):,} observations correspondent aux filtres'.replace(',', ' '))
    st.download_button('Télécharger la sélection CSV',p[['libelle','marque','taille','enseigne','famille','prix','prix_normal','est_promotion','date_collecte']].to_csv(index=False).encode('utf-8-sig'),'catalogue_selection.csv','text/csv')
    visible=p[['libelle','marque','taille','enseigne','famille','prix','prix_normal','est_promotion','date_collecte']].copy()
    for field in ['prix','prix_normal']:visible[field]=visible[field].map(money)
    visible=visible.rename(columns={'libelle':'Produit','marque':'Marque','taille':'Conditionnement','enseigne':'Enseigne','famille':'Famille','prix':'Prix observé','prix_normal':'Prix normal','est_promotion':'Promotion','date_collecte':'Collecte'})
    st.dataframe(visible,hide_index=True,width='stretch')

elif section=='Promotions':
    p=products[products.est_promotion].copy()
    a,b,c=st.columns(3)
    a.metric('Promotions',len(p));b.metric('Carrefour',int((p.enseigne=='Carrefour').sum()));c.metric('Géant',int((p.enseigne=='Géant').sum()))
    p['Réduction TND']=[money(Decimal(n)-Decimal(v)) for n,v in zip(p.prix_normal,p.prix)]
    p['Remise']=[f'{100*(Decimal(n)-Decimal(v))/Decimal(n):.1f} %' if Decimal(n)>0 else 'Indisponible' for n,v in zip(p.prix_normal,p.prix)]
    p['Prix spécial']=p.prix.map(money);p['Prix normal']=p.prix_normal.map(money)
    st.markdown('#### Promotions à découvrir')
    ranked=p.assign(reduction=[(Decimal(n)-Decimal(v))/Decimal(n) for n,v in zip(p.prix_normal,p.prix)]).sort_values('reduction',ascending=False)
    cards=st.columns(3)
    for i,(_,row) in enumerate(ranked.head(6).iterrows()):
        with cards[i%3]:
            st.markdown(f'<div class="rep-card"><div class="rep-brand">{html.escape(str(row.marque))} · {html.escape(row.Remise)}</div><h4>{html.escape(row.libelle)}</h4><p>{html.escape(str(row.taille))}</p><div class="rep-price">{html.escape(row["Prix spécial"])}</div><p>Prix normal : {html.escape(row["Prix normal"])}</p></div>',unsafe_allow_html=True)
    st.markdown('#### Toutes les promotions')
    st.dataframe(p[['libelle','marque','taille','enseigne','Prix spécial','Prix normal','Réduction TND','Remise']],hide_index=True,width='stretch')
    st.caption('Remise par référence. Aucune économie interenseignes ne découle de cette seule promotion.')

elif section=='Rapprochement':
    active=pairs[pairs.actif]
    a,b,c,d=st.columns(4)
    a.metric('Candidats actifs',f'{len(active):,}'.replace(',',' '));b.metric('Règles actives',int((active.methode=='REGLES').sum()));c.metric('Fuzzy actifs',int((active.methode=='FUZZY').sum()));d.metric('Faibles',int(active.faible.sum()))
    st.caption('30 753 conservés = 25 688 actifs + 5 065 historiques. Projection locale, distincte du rapport Power BI historique.')
    mode=st.selectbox('Liste',['Plan de revue','Tous les candidats'])
    history=st.checkbox('Inclure les candidats historiques hors pool')
    family=st.selectbox('Famille',families)
    method=st.selectbox('Méthode',['Toutes','REGLES','FUZZY'])
    query=st.text_input('Produit ou marque')
    p=pairs.copy()
    if mode=='Plan de revue':
        ranks={k:i for i,k in enumerate(plan['pair_ids'])};p=p[p.pair_id.isin(ranks)].copy();p['Rang du plan']=p.pair_id.map(ranks)+1;p=p.sort_values('Rang du plan')
    if not history:p=p[p.actif]
    if family!='Toutes':p=p[p.famille==family]
    if method!='Toutes':p=p[p.methode==method]
    if query:p=p[(p.libelle_carrefour.fillna('')+' '+p.libelle_geant.fillna('')+' '+p.marque_carrefour.fillna('')+' '+p.marque_geant.fillna('')).str.contains(query,case=False,regex=False)]
    st.write(f'{len(p)} paires affichées. Le plan conserve {plan["total"]} lignes, dont 67 historiques.')
    fields=['libelle_carrefour','marque_carrefour','taille_carrefour','libelle_geant','marque_geant','taille_geant','famille','methode','score','faible','statut','actif','pair_id']
    if 'Rang du plan' in p:fields=['Rang du plan']+fields
    st.dataframe(p[fields],hide_index=True,width='stretch')
    st.warning('Le score classe les candidats, il ne constitue pas une probabilité. Aucune paire n’est VALIDEE. L’annotation reste dans l’interface locale.')

elif section=='Comparaisons validées':
    a,b,c=st.columns(3);a.metric('Produits comparables',0);b.metric('Couverture','0,00 %');c.metric('Économie potentielle','Indisponible')
    st.info('Aucune paire VALIDEE dans cet instantané. Les annotations humaines doivent être importées puis examinées par un dry-run de promotion. Aucune validation automatique.')
    st.caption('Base prévue : prix normal s’il existe, sinon prix observé. Au kg seulement si les deux unités de référence sont kg. Tolérance de collecte : deux jours par défaut.')

elif section=='Qualité et traçabilité':
    audit=data['audit'];rows=pd.DataFrame(audit['fichiers'])
    a,b,c,d=st.columns(4);a.metric('Lignes sources',19564);b.metric('Rejets',135);c.metric('Lignes doublons',976);d.metric('Lignes quarantaine',2764)
    st.subheader('19 564 = 15 689 + 135 + 976 + 2 764')
    st.caption('12 018 observations conservées proviennent de 15 689 lignes. Les paires Carrefour expliquent la différence.')
    names=['fichier','lignes_lues','observations_preparees','lignes_sources_conservees','lignes_rejetees','lignes_doublons','lignes_conflits','egalite']
    st.dataframe(rows[[f for f in names if f in rows]],hide_index=True,width='stretch')
    st.write('Rejeu vérifié : premier passage 12 018 faits ajoutés, deuxième passage zéro ajout et 12 018 déjà présents.')

elif section=='Power BI':
    st.subheader('Les six pages du rapport')
    st.warning('Le rapport est publié dans Power BI Service, mais son partage interactif est bloqué par la licence du compte. Ces exports antérieurs au reclassement restent consultables sans licence Power BI dans cette application.')
    pages=['Synthèse','Catalogue','Promotions','Comparaisons validées','Rapprochement','Qualité et traçabilité']
    page=st.selectbox('Page Power BI',pages)
    st.image(read_asset(f'assets/page_{pages.index(page)+1}.png'),caption=f'{page} — export avant reclassement Crèmerie',width='stretch')
    st.caption('La capture Rapprochement affiche 30 718 candidats et 137 règles. La projection locale présente 25 688 actifs et 172 règles.')

else:
    st.subheader('Modèle dimensionnel en flocon — ComparateurBI')
    st.caption('Schéma v2.0 : un fait unique et six dimensions. La catégorie dépend du produit, ce qui forme la branche en flocon.')
    st.image(SNOWFLAKE_SVG, width='stretch')
    st.caption('Liens 1 → N de la dimension vers la table dépendante. Vue simplifiée : les colonnes principales sont affichées. PK = clé primaire ; FK = clé étrangère.')
    st.info('PRIX_OBSERVE : date_key désigne le jour de collecte ; client_key et localite_key sont NULL. Le modèle prévoit aussi ACHAT_CLIENT. Aucun achat client n’est déduit des prix collectés.')
    with st.expander('Produits source et équivalences'):
        st.write('ref.produit_enseigne_source conserve le libellé vu chez chaque enseigne et son produit provisoire. Une correspondance validée peut désigner un produit canonique ; les clés des faits restent inchangées. Ces tables de rapprochement sont distinctes des six dimensions.')
    st.download_button('Télécharger le schéma SVG',SNOWFLAKE_SVG,'schema_floco_comparateur_bi.svg','image/svg+xml')
    st.subheader('Architecture du projet')
    st.write('11 CSV, staging brut, ETL Python, nettoyage et audit, modèle ComparateurBI v2.0 dans SQL Server 2012, matching et restitution.')
    st.subheader('Méthodes de rapprochement')
    st.write('Baseline v2 : marque normalisée, quantité convertie et mots distinctifs identiques. Marché sans marque : libellé normalisé et même type d’unité.')
    st.write('Fuzzy : TF-IDF caractères 3–5, similarité cosinus et score heuristique. Régression logistique implémentée pour l’évaluation future sur annotations humaines, avec séparation des produits entre entraînement et test.')
    st.info('Aucune métrique supervisée calculée dans cet instantané. Aucune prédiction de prix.')
    st.subheader('Limites')
    st.write('Collecte unique, magasins peu renseignés, tailles manquantes et libellés tronqués. Produit.bak reprend les descriptions des CSV et ne constitue pas un référentiel indépendant.')

st.markdown('<div class="rep-footer">REPÈRE · Ghofrane Toukebri · Projet décisionnel Carrefour × Géant · Collecte unique, aucune prédiction de prix.</div>',unsafe_allow_html=True)
