import test from 'node:test';
import assert from 'node:assert/strict';
import {PRESETS,DEFAULT_PRESET,FINANCE_VISIBLE_FIELDS,normalizeState,normalizePublicState,calculateFinance,sensitivity,financeAnnualRows} from './finance-model.mjs';
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,`${a} != ${b}`);
const scenario=(preset,values={})=>calculateFinance({preset,values});
test('Zurich source deck baseline reconciles cash result and break-even',()=>{
 const r=scenario('zurich');assert.equal(r.investment,60000);assert.equal(r.energy,60000);assert.equal(r.subscription,18000);assert.equal(r.energyMargin,3600);assert.equal(r.costs,5700);assert.equal(r.annualCash,15900);close(r.payback,60000/15900);assert.equal(r.cashflow[0].value,-60000);assert.equal(r.cashflow[10].value,99000);assert.equal(r.ebit,null);assert.equal(r.revenue,null);
});
test('Deck sensitivity reproduces CHF 15 / 25 / 35 annual outcomes',()=>{
 assert.deepEqual(sensitivity({preset:'zurich'}).map(r=>r.annualCash),[8700,15900,23100]);
});
test('Vacancy policy changes apartment subscription only; rent uses occupied apartments',()=>{
 const full=scenario('zurich',{vacancy:10});const pause=scenario('zurich',{vacancy:10,vacancyPolicy:'pause'});
 assert.equal(full.billable,60);assert.equal(pause.billable,54);assert.equal(full.subscription-pause.subscription,1800);assert.equal(full.energy,pause.energy);assert.equal(full.rent,25920);assert.equal(full.landlordNet,7920);
});
test('Zero-margin loss has no fabricated payback',()=>{
 const r=scenario('zurich',{subscription:0,margin:0});assert.equal(r.annualCash,-5700);assert.equal(r.payback,null);assert.ok(r.cashflow.at(-1).value<r.cashflow[0].value);
});
test('Papieri planning case reconciles 24 households, six chargers and all-in investment',()=>{
 const r=scenario('cham');close(r.expectedEvs,22.68);assert.equal(r.evs,24);assert.equal(r.chargers,6);assert.equal(r.energyPerUser,2600);assert.equal(r.energy,62400);assert.equal(r.investment,11700);assert.equal(r.subscription,15840);close(r.revenue,33405.6);close(r.energyCost,62400/0.98*0.2115);close(r.ebitda,17831.521224489796);close(r.ebit,16661.521224489796);close(r.payback,11700/r.annualCash);
});
test('Papieri bills access households, never chargers or all apartments',()=>{
 const r=scenario('cham',{subscription:100});assert.equal(r.subscription,24*100*12);assert.notEqual(r.subscription,6*100*12);assert.notEqual(r.subscription,270*100*12);
});
test('Landlord and resident costs use only access households and separate rent from energy',()=>{
 const r=scenario('cham');assert.equal(r.rent,24*60*12);assert.equal(r.landlordNet,1440);close(r.tenant.volto,60+2600/12*.2815);close(r.tenant.public,2600/12*.50);assert.ok(r.tenant.volto>r.tenant.public);assert.equal(r.tenant.rent,60);
});
test('All-in installation has no second hardware charge and legacy keys are ignored',()=>{
 const r=scenario('cham',{installCost:1950,hwCost:950,feePerBox:100});assert.equal(r.capexBox,1950);assert.equal(r.subscription,15840);assert.equal(r.state.values.hwCost,undefined);assert.equal(r.state.values.feePerBox,undefined);
});
test('Zero EV demand creates no phantom vehicle, box, sales or tenant comparison',()=>{
 const r=scenario('cham',{evShare:0});assert.equal(r.evs,0);assert.equal(r.chargers,0);assert.equal(r.investment,0);assert.equal(r.revenue,0);assert.equal(r.annualCash,0);assert.equal(r.tenant,null);assert.equal(r.slots.fullUsers,0);assert.equal(r.payback,null);assert.ok(r.cashflow.every(x=>Number.isFinite(x.value)));
});
test('Acquisition cash occurs exactly once, while annual allocated expense is displayed',()=>{
 const plain=scenario('cham'),withAcq=scenario('cham',{acqOn:'yes',acqCost:2500,contractYears:10});
 assert.equal(withAcq.investment-plain.investment,2500);close(withAcq.annualCash,plain.annualCash);close(withAcq.ebitda,plain.ebitda-250);close(withAcq.cashflow.at(-1).value,plain.cashflow.at(-1).value-2500);close(withAcq.payback,14200/plain.annualCash);
});
test('Grid loss reduces energy margin, fees scale with gross energy sales',()=>{
 const clean=scenario('cham',{gridLoss:0}),lossy=scenario('cham',{gridLoss:10});assert.ok(lossy.energyMargin<clean.energyMargin);assert.equal(lossy.payment,clean.payment);close(clean.payment,clean.energyRevenue*.025);
});
test('Subsidy cannot produce negative capex or a refund',()=>{
 const r=scenario('cham',{subsidy:10000});assert.equal(r.capex,0);assert.equal(r.investment,0);assert.ok(r.warnings.some(x=>x.includes('Förderbeitrag')));
});
test('Slot overbooking and insufficient time remain explicit; no false revenue throttling',()=>{
 const r=scenario('cham',{usersPerBox:8,daySlots:3,dayPerUser:3,nightPerUser:0,dayHours:0.5,boxPower:1});assert.ok(r.slots.overbooked>0);assert.equal(r.slots.timeOk,false);assert.equal(r.energy,62400);assert.ok(r.warnings.length>=2);
});
test('Zero booked slots and overlapping daily duration expose feasibility errors',()=>{
 const r=scenario('cham',{dayPerUser:0,nightPerUser:0,dayHours:15,nightHours:15});assert.equal(r.slots.kwhPerSlot,null);assert.equal(r.slots.dailyHoursOk,false);assert.ok(r.warnings.some(x=>x.includes('Keine Ladeslots')));
});
test('Zero user energy remains finite, and zero lifetime/divisors are normalized',()=>{
 const r=scenario('cham',{kmPerYear:0,lifetime:0,usersPerBox:0,contractYears:0});for(const k of ['annualCash','ebit','investment','energy'])assert.ok(Number.isFinite(r[k]));assert.equal(r.state.values.lifetime,1);assert.equal(r.state.values.usersPerBox,1);
});
test('Malformed, nonfinite, negative, unknown and out-of-range inputs are bounded',()=>{
 const s=normalizeState({preset:'zurich',values:{flats:-20,subscription:Infinity,margin:NaN,maintenance:200,vacancy:300,unexpected:'x'}});assert.equal(s.preset,'zurich');assert.equal(s.values.flats,0);assert.equal(s.values.subscription,25);assert.equal(s.values.margin,6);assert.equal(s.values.maintenance,100);assert.equal(s.values.vacancy,100);assert.equal(s.values.unexpected,undefined);
});
test('Defaults are immutable and edits do not contaminate next scenario',()=>{
 const s=normalizeState({preset:'zurich'});s.values.subscription=100;assert.equal(PRESETS.zurich.subscription,25);assert.equal(scenario('zurich').subscription,18000);
});
test('All schema boundary cases produce finite money and cash series',()=>{
 for(const preset of ['zurich','cham'])for(const values of [{},{flats:10000,evShare:100,evs:10000,kwhPerEv:100000},{flats:0,evShare:0,evs:0,chargers:0},{subscription:0,subscription:0,margin:0,markup:0}]){
 const r=scenario(preset,values);for(const key of ['investment','annualCash','energy','subscription','energyMargin','costs'])assert.ok(Number.isFinite(r[key]),`${preset}.${key}`);assert.ok(r.cashflow.every(x=>Number.isFinite(x.value)));assert.ok(r.payback===null||Number.isFinite(r.payback));
 }
});

test('Sensitivity labels and calculations stay aligned at upper and lower bounds',()=>{
 for(const [preset,key] of [['zurich','subscription'],['cham','subscription']]){
 for(const value of [0,1000]) {const rows=sensitivity({preset,values:{[key]:value}});assert.equal(new Set(rows.map(r=>r.value)).size,rows.length);for(const r of rows){assert.equal(r.value,r.state.values[key]);assert.ok(r.value>=0&&r.value<=1000);}}
 }
});

test('Cham is the default project while an explicit Zurich scenario remains available',()=>{
 assert.equal(DEFAULT_PRESET,'cham');assert.equal(normalizeState().preset,'cham');assert.equal(normalizeState({preset:'unexpected'}).preset,'cham');assert.equal(calculateFinance().investment,11700);assert.equal(normalizeState({preset:'zurich'}).preset,'zurich');
});
test('Removed finance controls cannot affect a public scenario through saved historical inputs',()=>{
 const state=normalizePublicState({preset:'cham',values:{subscription:65,acqOn:'yes',acqCost:99999,contractYears:1,publicPrice:200}});
 assert.equal(state.values.subscription,65);assert.equal(state.values.acqOn,'no');assert.equal(calculateFinance(state).investment,11700);
 const fields=FINANCE_VISIBLE_FIELDS.cham.flatMap(group=>group.fields).map(field=>field.key);
 for(const key of ['acqOn','acqCost','contractYears'])assert.ok(!fields.includes(key));
 assert.ok(fields.includes('publicPrice'));assert.equal(state.values.publicPrice,200);
 assert.ok(!financeAnnualRows(calculateFinance(state)).some(([label])=>/akquise|öffentliches ac/i.test(label)));
});
