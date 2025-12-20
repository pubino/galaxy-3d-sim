package astro.galaxy;

import java.awt.*;
import java.awt.event.*;
import java.applet.*;
import java.awt.image.*;
import java.util.*;
import java.io.*;
import java.net.*;
import java.text.*;
import javax.swing.*;

import myutil.*;
import myutil.Format;

class GalaxyCanvas3d extends Canvas implements ActionListener
{
	int n;
	Body3d[] p;
	double G, r0;
	double dt;
	int warp;
	double v_escape;
	double pathx[][], pathy[][], pathz[][];
	double dx[], dy[], dz[], dvx[], dvy[], dvz[]; 
	int integrator;
	final int ANIMATE=0;
	final int TRAPNEWT=1;
	final int EULER=2;

	javax.swing.Timer timer=null;

	double cmax0, cmax;

	public void setParams(
		int n,
		double m[],
		double x[],
		double y[],
		double z[],
		double vx[],
		double vy[],
		double vz[],
		double rad[],
		Color  col[],
		double G,
		double r0,
		double dt,
		int warp,
		double pathx[][],
		double pathy[][],
		double pathz[][],
		int integrator)
	{
	    setBackground(Color.black);
	    if (timer==null) {timer = new javax.swing.Timer (25, this);}

	    int i, j;

	    this.n = n;
	    p = new Body3d[n];
	    for (j=0; j<n; j++) p[j] = new Body3d();

	    for (j=0; j<n; j++) {
		p[j].m = m[j];
		p[j].x = x[j];
		p[j].y = y[j];
		p[j].z = z[j];
		p[j].vx = vx[j];
		p[j].vy = vy[j];
		p[j].vz = vz[j];
		p[j].rad = rad[j];
		p[j].col = col[j];
		p[j].escaped = false;
	    }

	    cmax = 0.1;
	    this.G = G;
	    this.r0 = r0;
	    this.dt = dt;
	    this.warp = warp;
	    this.pathx = pathx;
	    this.pathy = pathy;
	    this.pathz = pathz;
	    this.integrator = integrator;

	    dx = new double[n];
	    dy = new double[n];
	    dz = new double[n];
	    dvx = new double[n];
	    dvy = new double[n];
	    dvz = new double[n];

	    // if (n<=7) {cmax = 2;} // for the Lagrange case

	    v_escape = Math.sqrt(3*G*(n-1)/r0); 
	}

	public void destroy()
	{
	    timer.stop();
	    timer=null;
	}

	public void actionPerformed (ActionEvent event)
	{
	    int i, j, k;
	    double r03 = r0*r0*r0;
	    for (k=0; k<warp; k++) {
		for (j=0; j<n; j++) {
		    p[j].x += p[j].vx * dt;
		    p[j].y += p[j].vy * dt;
		    p[j].z += p[j].vz * dt;
		}
		for (j=0; j<n; j++) {
		    p[j].ax = 0; p[j].ay = 0; p[j].az = 0;
		    for (i=0; i<n; i++) {
			if (i != j) {
			    double r3 = dist3(p[i], p[j]);
			    if (r3<r03) r3=r03;
			    p[j].ax -= G * p[i].m * (p[j].x - p[i].x)/r3;
			    p[j].ay -= G * p[i].m * (p[j].y - p[i].y)/r3;
			    p[j].az -= G * p[i].m * (p[j].z - p[i].z)/r3;
			}
		    }
		}
		for (j=0; j<n; j++) {
		    p[j].vx += p[j].ax * dt;
		    p[j].vy += p[j].ay * dt;
		    p[j].vz += p[j].az * dt;
		}
	    }
	    paint(getGraphics());
	}

	public void setAnimEffects(double dt, int warp)
	{
	    this.dt = dt;
	    this.warp = warp;
	}

	double dist( Body3d pi, Body3d pj )
	{
	    double r;
	    double xdiff = pi.x - pj.x;
	    double ydiff = pi.y - pj.y;
	    double zdiff = pi.z - pj.z;
	    r = Math.sqrt(xdiff*xdiff + ydiff*ydiff + zdiff*zdiff);
	    return r;
	}

	double dist3( Body3d pi, Body3d pj )
	{
	    double r = dist(pi, pj);
	    return r*r*r;
	}

	/*
	public void repaint () { paint(); }
	public void update (Graphics g) { paint(); }
	public void paint (Graphics g) {paint();}
	*/

	public void paint (Graphics g) 
	{
	    int i, j;
	    double r;

	    GL.ginit(g, getSize().width, getSize().height, 
			    this,true);
	    cmax0 = 0;
	    for (j=0; j<n; j++) {
		double v = Math.sqrt(p[j].vx*p[j].vx + p[j].vy*p[j].vy);
		if (v > 6*v_escape) {p[j].escaped = true;}
		if (!p[j].escaped) {
		    if (p[j].x >  cmax0) cmax0 =  p[j].x;
		    if (p[j].x < -cmax0) cmax0 = -p[j].x;
		    if (p[j].y >  cmax0) cmax0 =  p[j].y;
		    if (p[j].y < -cmax0) cmax0 = -p[j].y;
		}
	    }
	    if (cmax0 > cmax) {
		cmax *= 2;
	    }
	    GL.ortho2( -cmax, cmax, -cmax, cmax);

	    GL.color(Color.black);
	    GL.clear();

	    //GL.color(Color.white);
	    if (pathx != null) {
		for (i=0; i<pathx.length; i++) {
		    GL.move2(pathx[i][0],pathy[i][0]);
		    for (j=1; j<pathx[i].length; j++) {
			float t = (float)(Math.atan(pathz[i][j])+0.5);
			if (t<0.2) t=(float)0.2;
			if (t>1.0) t=(float)1.0;
			GL.color(new Color(t,t,t));
			GL.draw2(pathx[i][j], pathy[i][j]);
		    }
		}
	    }

	    for (j=0; j<n; j++) {
		float t = (float)(Math.atan(p[j].z)+0.5);
		if (t<0) t=(float)0.0;
		if (t>1) t=(float)1.0;
		GL.color(new Color(t,(float)1.0,1-t));
		// g.setXORMode(p[j].col);
		r = p[j].rad;
		if (r < cmax/200) r = cmax/200;
		GL.circf(p[j].x, p[j].y, r);
	    }

	    GL.swapbuffers();
	}
}
