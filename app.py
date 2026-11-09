"""Application Streamlit de consultation, autonome, sans accès SQL ni annotations."""
from pathlib import Path
from decimal import Decimal
import json
from zipfile import ZipFile
import pandas as pd
import streamlit as st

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
st.title('REPÈRE / Carrefour × Géant')
st.caption('Projet BI de Ghofrane Toukebri · Collecte des 11–12 janvier 2025 · TND')
st.info('Version de consultation : instantané préparé le 9 novembre 2026. Aucune connexion au SQL Server local. La famille Crèmerie et ses 35 règles sont une projection locale ; leur migration SQL reste en attente.')
section=st.sidebar.radio('Navigation',['Synthèse','Catalogue','Promotions','Rapprochement','Comparaisons validées','Qualité et traçabilité','Power BI','Méthodes et limites'])
st.sidebar.markdown('**Ghofrane Toukebri**')
st.sidebar.caption('Consultation uniquement. Aucun label personnel ne figure dans cette application.')
families=['Toutes']+sorted(products['famille'].unique())

if section=='Synthèse':
    selected=st.selectbox('Famille',families)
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
            st.subheader('Observations par famille');st.bar_chart(p.groupby('famille').size().rename('Observations'))
        with b:
            st.subheader('Observations par enseigne');st.bar_chart(p.groupby('enseigne').size().rename('Observations'))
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
    st.write(f'{len(p)} observations')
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
    st.subheader('Architecture du projet')
    st.write('11 CSV, staging brut, ETL Python, nettoyage et audit, modèle ComparateurBI v2.0 dans SQL Server 2012, matching et restitution.')
    st.subheader('Méthodes de rapprochement')
    st.write('Baseline v2 : marque normalisée, quantité convertie et mots distinctifs identiques. Marché sans marque : libellé normalisé et même type d’unité.')
    st.write('Fuzzy : TF-IDF caractères 3–5, similarité cosinus et score heuristique. Régression logistique implémentée pour l’évaluation future sur annotations humaines, avec séparation des produits entre entraînement et test.')
    st.info('Aucune métrique supervisée calculée dans cet instantané. Aucune prédiction de prix.')
    st.subheader('Limites')
    st.write('Collecte unique, magasins peu renseignés, tailles manquantes et libellés tronqués. Produit.bak reprend les descriptions des CSV et ne constitue pas un référentiel indépendant.')
