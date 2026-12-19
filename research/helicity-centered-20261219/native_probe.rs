// Reuse only the original engine read and pinned input recipes.
include!("../helicity-pairing-20261219/native_probe.rs");

const C8: [(isize, i64); 2] = [(-1, 1), (0, 1)];
const C64: [(isize, i64); 4] = [(-2, -1), (-1, 9), (0, 9), (1, -1)];

fn tensor(weights: &[(isize, i64)]) -> Vec<([isize; 3], i64)> {
    let mut terms = Vec::new();
    for &(x, wx) in weights {
        for &(y, wy) in weights {
            for &(z, wz) in weights {
                terms.push(([x,y,z],wx*wy*wz));
            }
        }
    }
    terms
}

fn face_index(head: [usize;3], t: [isize;3], l: usize) -> usize {
    encode(std::array::from_fn(|i|
        (head[i] as isize + t[i]).rem_euclid(l as isize) as usize), l)
}

// Direct tensor sum, rather than the separable Python filter.
fn int_num(l:usize, a:&[[f64;3]], omega:&[[f64;3]], terms:&[([isize;3],i64)]) -> i64 {
    let mut total=0i64;
    for (s,row) in a.iter().enumerate() {
        for i in 0..3 {
            let head=decode(step(s,i,l,1),l);
            let value=terms.iter().map(|&(t,w)| w*(omega[face_index(head,t,l)][i] as i64)).sum::<i64>();
            total+=(row[i] as i64)*value;
        }
    }
    total
}

fn float_num(l:usize, a:&[[f64;3]], omega:&[[f64;3]], terms:&[([isize;3],i64)]) -> f64 {
    let mut total=0.;
    for (s,row) in a.iter().enumerate() {
        for i in 0..3 {
            let head=decode(step(s,i,l,1),l);
            let value=terms.iter().map(|&(t,w)| w as f64*omega[face_index(head,t,l)][i]).sum::<f64>();
            total+=row[i]*value;
        }
    }
    total
}

fn orientation_control(l:usize) -> (Vec<[f64;3]>,Vec<f64>) {
    let (ks, aa, bb)=([1.,3.,-4.],[3.,-1.,0.],[-4.,-12.,-10.]);
    let h=2.*PI/l as f64;
    let mut a=Vec::new();
    let mut phi=Vec::new();
    for s in 0..l*l*l {
        let coords=decode(s,l);
        let theta=h*(0..3).map(|i| ks[i]*coords[i] as f64).sum::<f64>();
        phi.push(theta.sin());
        a.push(std::array::from_fn(|i| {
            let end=theta+ks[i]*h;
            (aa[i]*(end.sin()-theta.sin())+bb[i]*(theta.cos()-end.cos()))/ks[i]
        }));
    }
    (a,phi)
}

#[test]
fn registered_centered_helicity() {
    let t8=tensor(&C8);
    let t64=tensor(&C64);
    for l in [3,4,5] {
        let name=if l==3 {"planted"} else {"dense-integer"};
        let (a,phi)=integer_fixture(l,l==3);
        let ag=add_gradient(l,&a,&phi);
        let f=faces(l,&a);
        assert_eq!(f,faces(l,&ag));
        let mut nums=Vec::new();
        for (phase,field) in [("base",&a),("gauge",&ag)] {
            let v=checked_values(l,field);
            let c8=int_num(l,field,&f,&t8);
            let c64=int_num(l,field,&f,&t64);
            nums.push((c8,c64));
            println!("CENTERED_ROW {}",json!({"name":name,"L":l,"phase":phase,
                "native_original":v[0],"original":v[1],"shifted":v[2],"backward":v[3],
                "C8_numerator":c8,"C64_numerator":c64}));
        }
        assert_eq!(nums[0],nums[1]);
    }
    for name in ["oblique","no-head-phase"] {
        for l in [12,24,48] {
            let (a,phi)=if name=="oblique" {oblique(l)} else {orientation_control(l)};
            let ag=add_gradient(l,&a,&phi);
            let mut values=Vec::new();
            for (phase,field) in [("base",&a),("gauge",&ag)] {
                let f=faces(l,field);
                let v=checked_values(l,field);
                let c8=float_num(l,field,&f,&t8)/8.;
                let c64=float_num(l,field,&f,&t64)/4096.;
                values.push([c8,c64]);
                println!("CENTERED_ROW {}",json!({"name":name,"L":l,"phase":phase,
                    "native_original":v[0],"original":v[1],"shifted":v[2],"backward":v[3],
                    "C8":c8,"C64":c64}));
            }
            for i in 0..2 {
                assert!((values[1][i]-values[0][i]).abs() <= 1e-10*values[0][i].abs().max(1.));
            }
        }
    }
}
